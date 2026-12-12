from Admin.GetSession import hash_token
from _Lib.Database import ConnectToDatabase


def logout_admin(authorization):
	"""Ends the session, if there is one."""
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM sessions WHERE tokenHash = %s', (hash_token(authorization),))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
