from Admin.GetSession import get_session
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def delete_user(authorization, user_id):
	"""Admin only. Family links and sessions are removed by the database."""
	session = get_session(authorization)
	if not session:
		return LoggedOut()
	if user_id == session['userId']:
		return {'success': False, 'message': 'You cannot delete yourself.'}

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM users WHERE id = %s', (user_id,))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
