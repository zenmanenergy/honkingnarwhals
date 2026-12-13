from Admin.GetSession import get_session
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

# Never select passwordHash into anything sent to the browser.
USER_COLUMNS = 'id, firstName, lastName, email, phone, address, age, school, isStudent, isParent, isMentor, isAdmin, canSignIn, isScreened, usuallyFridays, createdAt'
ROLES = {'student': 'isStudent', 'parent': 'isParent', 'mentor': 'isMentor', 'admin': 'isAdmin'}


def get_users(authorization, search='', role='', limit=50, offset=0):
	"""Admin only. Filters by role and by name, email or school."""
	if not get_session(authorization):
		return LoggedOut()

	limit = max(1, min(limit, 200))
	offset = max(0, offset)
	conditions = []
	params = []
	if role in ROLES:
		conditions.append(f'{ROLES[role]} = 1')
	if search.strip():
		columns = ['firstName', 'lastName', "CONCAT(firstName, ' ', lastName)", 'email', 'school']
		conditions.append('(' + ' OR '.join(f'{column} LIKE %s' for column in columns) + ')')
		params = [f'%{search.strip()}%'] * len(columns)
	where = 'WHERE ' + ' AND '.join(conditions) if conditions else ''

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute(f'SELECT COUNT(*) AS total FROM users {where}', params)
		total = cursor.fetchone()['total']
		cursor.execute(f'SELECT {USER_COLUMNS} FROM users {where} ORDER BY lastName, firstName, id LIMIT %s OFFSET %s', params + [limit, offset])
		return {'success': True, 'total': total, 'users': cursor.fetchall() or []}
	finally:
		connection.close()
