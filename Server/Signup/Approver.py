from Admin.GetSession import hash_token
from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def not_approver(authorization):
	"""None if this is an admin, signed in either way. Otherwise the answer to send back.
	Admins who are also members sign in as members, and still need to approve from their phone."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if member['viewAs']:
		return {'success': False, 'message': 'Switch back to admin first.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT isAdmin FROM users WHERE id = %s', (member['id'],))
		if cursor.fetchone()['isAdmin']:
			return None
		return {'success': False, 'message': 'Only an admin can do this.'}
	finally:
		connection.close()
