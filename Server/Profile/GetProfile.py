from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def get_profile(authorization):
	"""Your own details, your family and your picture."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT id, firstName, lastName, email, phone, age, school, isStudent, isParent, isMentor, isAdmin FROM users WHERE id = %s', (member['id'],))
		person = cursor.fetchone()
		cursor.execute('SELECT users.firstName, users.lastName FROM families JOIN users ON users.id = families.parentId WHERE families.studentId = %s ORDER BY users.firstName', (member['id'],))
		parents = [f"{row['firstName']} {row['lastName']}" for row in cursor.fetchall()]
		cursor.execute('SELECT users.firstName, users.lastName FROM families JOIN users ON users.id = families.studentId WHERE families.parentId = %s ORDER BY users.firstName', (member['id'],))
		children = [f"{row['firstName']} {row['lastName']}" for row in cursor.fetchall()]
		cursor.execute('SELECT image FROM avatars WHERE userId = %s', (member['id'],))
		picture = cursor.fetchone()
		return {'success': True, 'person': person, 'parents': parents, 'children': children, 'picture': picture['image'] if picture else ''}
	finally:
		connection.close()
