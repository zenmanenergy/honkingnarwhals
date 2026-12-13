from Admin.GetSession import hash_token, renew
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

PERSON = 'users.id, users.firstName, users.isStudent, users.isParent, users.isMentor, users.usuallyFridays'

# Role an admin can look at the site as -> the one flag that stays on.
VIEWS = {'mentor': 'isMentor', 'student': 'isStudent', 'parent': 'isParent'}


def get_member(authorization):
	"""The signed-in person, from a member session or an admin session. None if neither.
	An admin who has switched roles gets only that role's rights until they switch back."""
	token_hash = hash_token(authorization)
	if not token_hash:
		return None
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute(
			f"SELECT {PERSON}, CASE WHEN sessions.kind = 'admin' AND users.isAdmin = 1 THEN 1 ELSE 0 END AS isAdmin, users.isAdmin AS canSwitch, sessions.viewAs "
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
			view = member['viewAs'] if member['canSwitch'] and member['viewAs'] in VIEWS else ''
			member['viewAs'] = view
			if view:
				member.update({'isStudent': 0, 'isParent': 0, 'isMentor': 0, 'isAdmin': 0, VIEWS[view]: 1})
				if view != 'parent':
					member['children'] = []
		return member
	finally:
		connection.close()


def get_me(authorization):
	member = get_member(authorization)
	return {'success': True, 'member': member} if member else LoggedOut()
