from Chat.Channels import can_read, is_lead
from Chat.Private import access
from Chat.Typing import who_is_typing
from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID

PAGE = 60


def get_messages(authorization, channel, before=''):
	"""The newest messages, or the ones before a point. Looking at the newest marks the channel read."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	earlier = int(before) if before.isdigit() else 0
	cursor, connection = ConnectToDatabase()
	try:
		private = access(cursor, member, channel)
		if not private and not can_read(member, channel):
			return {'success': False, 'message': 'You are not in that chat.'}
		cursor.execute(
			'SELECT chatMessages.id, chatMessages.userId, chatMessages.body, chatMessages.sentAt, chatMessages.removedBy, users.firstName, users.lastName, users.isMentor, users.isAdmin, avatars.version AS picture, chatPhotos.width, chatPhotos.height '
			'FROM chatMessages LEFT JOIN users ON users.id = chatMessages.userId LEFT JOIN avatars ON avatars.userId = chatMessages.userId LEFT JOIN chatPhotos ON chatPhotos.messageId = chatMessages.id WHERE chatMessages.channel = %s AND chatMessages.sentAt < %s '
			'ORDER BY chatMessages.sentAt DESC LIMIT %s', (channel, earlier or 9000000000000000, PAGE))
		rows = cursor.fetchall()[::-1]
		lead = is_lead(member)
		messages = []
		for row in rows:
			mine = row['userId'] == member['id']
			removed = bool(row['removedBy'])
			messages.append({
				'id': row['id'], 'from': row['userId'] or '', 'picture': row['picture'] or 0, 'sentAt': row['sentAt'], 'mine': mine, 'removed': removed,
				'body': '' if removed else row['body'],
				# The size only, so the page can leave room. The photo itself is fetched once.
				'photo': {'width': row['width'], 'height': row['height']} if row['width'] and not removed else None,
				'name': f"{row['firstName']} {(row['lastName'] or '')[:1]}".strip() if row['firstName'] else 'Former member',
				'mentor': bool(row['isMentor'] or row['isAdmin']),
				'canRemove': not removed and ((mine and not private['students']) if private else (mine or lead))})

		if not earlier:
			read_at = rows[-1]['sentAt'] if rows else 0
			cursor.execute('SELECT id, readAt FROM chatReads WHERE userId = %s AND channel = %s', (member['id'], channel))
			read = cursor.fetchone()
			if not read:
				cursor.execute('INSERT IGNORE INTO chatReads (id, userId, channel, readAt) VALUES (%s, %s, %s, %s)', (NewUUID('CHR'), member['id'], channel, read_at))
			elif read['readAt'] < read_at:
				cursor.execute('UPDATE chatReads SET readAt = %s WHERE id = %s', (read_at, read['id']))
			# Read here, so nothing held back for later needs to arrive.
			path = f'/chat?c={channel}'
			cursor.execute("DELETE FROM notices WHERE userId = %s AND path = %s AND status = 'new'", (member['id'], path))
			cursor.execute('UPDATE notices SET seen = 1 WHERE userId = %s AND path = %s AND seen = 0', (member['id'], path))
			connection.commit()
		return {'success': True, 'typing': who_is_typing(cursor, channel, member['id']), 'messages': messages, 'more': len(rows) == PAGE}
	finally:
		connection.close()
