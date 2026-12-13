import time

from Chat.Channels import can_post
from Chat.Private import access, label, pair_of
from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID

# The page says so every 3 seconds while someone types. In microseconds, like sentAt.
LASTS = 7_000_000


def set_typing(authorization, channel):
	"""Notes that this person is writing. Only for someone who could send there."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	now = time.time_ns() // 1000
	cursor, connection = ConnectToDatabase()
	try:
		if pair_of(channel):
			private = access(cursor, member, channel)
			allowed = bool(private and private['canPost'])
		else:
			allowed = can_post(member, channel)
		if not allowed:
			return {'success': False, 'message': 'You cannot post there.'}
		cursor.execute('SELECT id FROM chatTyping WHERE userId = %s AND channel = %s', (member['id'], channel))
		row = cursor.fetchone()
		if row:
			cursor.execute('UPDATE chatTyping SET typedAt = %s WHERE id = %s', (now, row['id']))
		else:
			cursor.execute('INSERT IGNORE INTO chatTyping (id, userId, channel, typedAt) VALUES (%s, %s, %s, %s)', (NewUUID('CTY'), member['id'], channel, now))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()


def who_is_typing(cursor, channel, member_id):
	"""Names of the others writing now. The caller has already checked that the chat may be read."""
	cursor.execute('SELECT users.firstName, users.lastName FROM chatTyping JOIN users ON users.id = chatTyping.userId '
		'WHERE chatTyping.channel = %s AND chatTyping.typedAt > %s AND chatTyping.userId <> %s ORDER BY users.firstName',
		(channel, time.time_ns() // 1000 - LASTS, member_id))
	return [label(row) for row in cursor.fetchall()]
