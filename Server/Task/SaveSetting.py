from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def save_setting(authorization, name, value):
	"""The robot description and season priorities that Claude reads."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isMentor'] or member['isAdmin']) or name not in ('robot', 'priorities', 'dates'):
		return {'success': False, 'message': 'Only a mentor or admin can change that.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM settings WHERE name = %s', (name,))
		cursor.execute('INSERT INTO settings (name, value) VALUES (%s, %s)', (name, value[:4000]))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
