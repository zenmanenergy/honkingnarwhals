from Admin.GetSession import hash_token
from Member.GetMember import VIEWS, get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def switch_view(authorization, view):
	"""Admins only. Shows the site to this device as one role; '' goes back. No account is changed."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not member['canSwitch']:
		return {'success': False, 'message': 'Only an admin can switch roles.'}
	if view and view not in VIEWS:
		return {'success': False, 'message': 'That is not a role.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('UPDATE sessions SET viewAs = %s WHERE tokenHash = %s', (view, hash_token(authorization)))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
