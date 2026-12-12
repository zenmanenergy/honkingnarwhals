from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def save_usual(authorization, user_id, on):
	"""Sets 'I usually come Fridays' for yourself or your child."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if user_id not in [member['id']] + [child['id'] for child in member['children']] and not member['isAdmin']:
		return {'success': False, 'message': 'You can only change this for yourself or your children.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('UPDATE users SET usuallyFridays = %s WHERE id = %s', (1 if on == '1' else 0, user_id))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
