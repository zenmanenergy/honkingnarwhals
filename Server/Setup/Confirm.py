from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def confirm(authorization):
	"""The person tapped the check."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('UPDATE appStatus SET confirmedAt = UTC_TIMESTAMP() WHERE userId = %s AND askedAt IS NOT NULL', (member['id'],))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
