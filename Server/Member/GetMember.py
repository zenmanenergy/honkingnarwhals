from Admin.GetSession import hash_token, renew
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

PERSON = 'users.id, users.firstName, users.isStudent, users.isParent, users.isMentor, users.usuallyFridays'


def get_member(authorization):
	"""The signed-in person, from a member session or an admin session. None if neither."""
	token_hash = hash_token(authorization)
	if not token_hash:
		return None
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute(
			f"SELECT {PERSON}, CASE WHEN sessions.kind = 'admin' AND users.isAdmin = 1 THEN 1 ELSE 0 END AS isAdmin "
			'FROM sessions JOIN users ON users.id = sessions.userId '
			'WHERE sessions.tokenHash = %s AND sessions.expiresAt > UTC_TIMESTAMP() '
			"AND ((sessions.kind = 'member' AND users.canSignIn = 1) OR (sessions.kind = 'admin' AND users.isAdmin = 1))",
			(token_hash,)
		)
		member = cursor.fetchone()
		if member:
			renew(cursor, connection, token_hash)
			cursor.execute('SELECT users.id, users.firstName FROM families JOIN users ON users.id = families.studentId WHERE families.parentId = %s', (member['id'],))
			member['children'] = cursor.fetchall()
		return member
	finally:
		connection.close()


def get_me(authorization):
	member = get_member(authorization)
	return {'success': True, 'member': member} if member else LoggedOut()
