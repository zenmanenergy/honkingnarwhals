from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def delete_log(authorization, log_id):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isMentor'] or member['isAdmin']):
		return {'success': False, 'message': 'Only a mentor or admin can delete a log.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM logs WHERE id = %s', (log_id,))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
