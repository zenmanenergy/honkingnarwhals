from Chat.Channels import CHANNELS, can_read, is_lead
from Chat.Private import access, pair_of, parents_of
from Member.GetMember import get_member
from Notify.Concern import email_concern, flag_concern
from Notify.Queue import once, queue
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def moderate(authorization, message_id, action):
	"""remove: your own message, or any if you are a mentor. report: tells every mentor now."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT channel, userId FROM chatMessages WHERE id = %s', (message_id,))
		message = cursor.fetchone()
		private = access(cursor, member, message['channel']) if message else None
		if not message or not (private or can_read(member, message['channel'])):
			return {'success': False, 'message': 'That message is not available.'}
		emails = []
		path = f"/chat?c={message['channel']}"
		what = 'A private chat message' if private else f"A message in {CHANNELS[message['channel']]['name']}"
		if action == 'remove':
			mine = message['userId'] == member['id']
			if private and (private['students'] or not mine):
				return {'success': False, 'message': 'Messages in that chat cannot be removed.'}
			if not private and not (mine or is_lead(member)):
				return {'success': False, 'message': 'Only a mentor can remove that.'}
			cursor.execute('UPDATE chatMessages SET removedBy = %s WHERE id = %s AND removedBy IS NULL', (member['id'], message_id))
		elif action == 'report':
			cursor.execute('UPDATE chatMessages SET reported = 1 WHERE id = %s', (message_id,))
			if once(cursor, f'report:{message_id}'):
				emails = report_private(cursor, message['channel'], private['ids'], path) if private else flag_concern(cursor, what, path)
		else:
			return {'success': False, 'message': 'Unknown action.'}
		connection.commit()
	finally:
		connection.close()
	email_concern(emails, what, path)
	return {'success': True}


def report_private(cursor, channel, members, path):
	"""Tells mentors who are not in the chat, so nobody handles a report about themselves."""
	cursor.execute('SELECT id, email FROM users WHERE isMentor = 1 OR isAdmin = 1')
	mentors = [row for row in cursor.fetchall() if row['id'] not in members]
	if not mentors:
		# No mentor outside the chat, so the parents of the students in it are told instead.
		ids = {parent['id'] for student in pair_of(channel) for parent in parents_of(cursor, student)} - set(members)
		for parent_id in ids:
			cursor.execute('SELECT id, email FROM users WHERE id = %s', (parent_id,))
			mentors.append(cursor.fetchone())
	queue(cursor, [row['id'] for row in mentors], 'a private chat message was reported. Please read it now.', path, kind='safety', urgent=True)
	return [row['email'] for row in mentors if row['email']]
