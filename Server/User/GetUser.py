from Admin.GetSession import get_session
from User.GetUsers import USER_COLUMNS
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.Skills import SKILLS


def get_user(authorization, user_id):
	"""Admin only. One person with their parents and children."""
	if not get_session(authorization):
		return LoggedOut()

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute(f'SELECT {USER_COLUMNS} FROM users WHERE id = %s', (user_id,))
		user = cursor.fetchone()
		if not user:
			return {'success': False, 'message': 'That user no longer exists.'}
		query = 'SELECT users.id, users.firstName, users.lastName FROM families JOIN users ON users.id = families.{other} WHERE families.{own} = %s ORDER BY users.firstName'
		cursor.execute(query.format(other='parentId', own='studentId'), (user_id,))
		parents = cursor.fetchall()
		cursor.execute(query.format(other='studentId', own='parentId'), (user_id,))
		children = cursor.fetchall()
		cursor.execute('SELECT skill FROM skills WHERE userId = %s', (user_id,))
		user['skills'] = [row['skill'] for row in cursor.fetchall()]
		return {'success': True, 'skillList': SKILLS, 'user': user, 'parents': parents, 'children': children}
	finally:
		connection.close()
