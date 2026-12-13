import time

from Chat.Channels import CHANNELS, can_post, member_ids
from Chat.Photo import is_photo
from Chat.Private import access, keep_mentor, label, pair_of, parents_of, person
from Member.GetMember import get_member
from Notify.Queue import queue
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID

LENGTH = 1000
PER_MINUTE = 20


def send_chat(authorization, channel, text, image='', width='', height=''):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	text = text.strip()
	if image and not is_photo(image, width, height):
		return {'success': False, 'message': 'That photo could not be used.'}
	if not (text or image) or len(text) > LENGTH:
		return {'success': False, 'message': f'Messages can be up to {LENGTH} characters.'}

	now = time.time_ns() // 1000
	cursor, connection = ConnectToDatabase()
	try:
		pair = pair_of(channel)
		if pair:
			private = access(cursor, member, channel)
			if not private or not private['canPost']:
				return {'success': False, 'message': (private or {}).get('note') or 'You cannot message that person.'}
		elif not can_post(member, channel):
			return {'success': False, 'message': 'You cannot post in that channel.'}
		cursor.execute('SELECT 1 AS ok FROM chatMessages WHERE channel = %s LIMIT 1', (channel,))
		started = not cursor.fetchone()
		cursor.execute('SELECT COUNT(*) AS n FROM chatMessages WHERE userId = %s AND sentAt > %s', (member['id'], now - 60_000_000))
		if cursor.fetchone()['n'] >= PER_MINUTE:
			return {'success': False, 'message': 'Slow down a little, then send it again.'}
		message_id = NewUUID('CHT')
		cursor.execute('INSERT INTO chatMessages (id, channel, userId, body, sentAt) VALUES (%s, %s, %s, %s, %s)',
			(message_id, channel, member['id'], text, now))
		if image:
			cursor.execute('INSERT INTO chatPhotos (id, messageId, image, width, height) VALUES (%s, %s, %s, %s, %s)',
				(NewUUID('CPH'), message_id, image, int(width), int(height)))
		cursor.execute('DELETE FROM chatTyping WHERE userId = %s AND channel = %s', (member['id'], channel))

		# One notification per chat until the person looks, so a busy chat does not bury their phone.
		path = f'/chat?c={channel}'
		cursor.execute('SELECT userId FROM notices WHERE path = %s AND seen = 0', (path,))
		waiting = {row['userId'] for row in cursor.fetchall()}
		if pair:
			if private['mentorId']:
				keep_mentor(cursor, channel, private['mentorId'])
			people, kind = private['ids'], 'c-direct'
			line = f"{member['firstName']} (private): {text[:120] or 'sent a photo'}"
		else:
			people, kind = member_ids(cursor, channel), f'c-{channel}'
			line = f"{member['firstName']} in {CHANNELS[channel]['name']}: {text[:120] or 'sent a photo'}"
		queue(cursor, [one for one in people if one not in waiting], line, path, skip=member['id'], kind=kind, email=False, named=False)
		if pair:
			tell_parents(cursor, pair, private['mentorId'], path, started, waiting)
		connection.commit()
		return {'success': True}
	finally:
		connection.close()


def tell_parents(cursor, pair, mentor_id, path, started, waiting):
	"""Parents hear when their child is in a new private chat (by email if they lack the app),
	then once about new messages until they look. Neither can be turned off."""
	inside = set(pair) | {mentor_id}
	one, two = person(cursor, pair[0]), person(cursor, pair[1])
	for student, other in ((one, two), (two, one)):
		if not student or not other or not student['isStudent']:
			continue
		parents = [parent['id'] for parent in parents_of(cursor, student['id']) if parent['id'] not in inside]
		who = label(other)
		if mentor_id:
			who += f' and {label(person(cursor, mentor_id))}'
		if started:
			queue(cursor, parents, f"{student['firstName']} has a new private chat with {who}. You can read it in Chat.",
				path, kind='direct', urgent=True)
		else:
			queue(cursor, [parent for parent in parents if parent not in waiting], f"new messages in {student['firstName']}'s chat with {who}.",
				path, kind='direct', email=False)
