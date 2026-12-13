from werkzeug.security import check_password_hash, generate_password_hash

from Admin.GetSession import hash_token
from Member.GetMember import get_member
from Member.SignIn import MINIMUM_PASSWORD
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def failed(message):
	return {'success': False, 'message': message}


def change_password(authorization, current, new_password):
	"""Needs the old password. Signs out this person's other devices."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not MINIMUM_PASSWORD <= len(new_password) <= 200:
		return failed(f'The new password needs at least {MINIMUM_PASSWORD} characters.')
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT email, passwordHash FROM users WHERE id = %s', (member['id'],))
		person = cursor.fetchone()
		if not person['passwordHash'] or not check_password_hash(person['passwordHash'], current):
			return failed('The current password is not right.')
		# People who share an email are told apart by their password.
		cursor.execute('SELECT passwordHash FROM users WHERE email = %s AND id <> %s AND passwordHash IS NOT NULL', (person['email'], member['id']))
		if any(check_password_hash(row['passwordHash'], new_password) for row in cursor.fetchall()):
			return failed('Choose a different password.')
		cursor.execute('UPDATE users SET passwordHash = %s, mustChangePassword = 0 WHERE id = %s', (generate_password_hash(new_password), member['id']))
		cursor.execute('DELETE FROM sessions WHERE userId = %s AND tokenHash <> %s', (member['id'], hash_token(authorization)))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
