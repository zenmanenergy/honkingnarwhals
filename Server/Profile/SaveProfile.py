from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def save_profile(authorization, phone, school):
	"""Only what a person can safely change. Names and email addresses are changed by an admin."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	phone, school = phone.strip(), school.strip()
	if len(phone) > 30 or len(school) > 200:
		return {'success': False, 'message': 'One of the fields is too long.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('UPDATE users SET phone = %s, school = %s WHERE id = %s', (phone, school, member['id']))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
