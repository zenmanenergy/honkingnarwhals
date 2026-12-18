from werkzeug.security import check_password_hash, generate_password_hash

from Admin.GetSession import get_session
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

STARTER = 'password'


def reset_password(authorization, user_id):
	"""Admin only. Sets one person's password to the starter word and makes them choose their own at the next sign-in.
	Someone who shares an email with another person still on the starter word gets the word, a dash and their first name,
	because the password is what tells people with the same email apart. Returns the password to tell them."""
	session = get_session(authorization)
	if not session:
		return LoggedOut()
	if user_id == session['userId']:
		return {'success': False, 'message': 'Change your own password from My profile.'}

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT id, firstName, email, canSignIn, isAdmin FROM users WHERE id = %s', (user_id,))
		person = cursor.fetchone()
		if not person:
			return {'success': False, 'message': 'That user no longer exists.'}
		if not person['email']:
			return {'success': False, 'message': 'They need an email address to sign in.'}
		if not (person['canSignIn'] or person['isAdmin']):
			return {'success': False, 'message': 'Turn on Can sign in for them first.'}

		password = STARTER
		cursor.execute('SELECT passwordHash FROM users WHERE email = %s AND id <> %s AND passwordHash IS NOT NULL', (person['email'], user_id))
		if any(check_password_hash(row['passwordHash'], STARTER) for row in cursor.fetchall()):
			first = person['firstName'].strip().lower().replace(' ', '')
			password = f'{STARTER}-{first}'
			cursor.execute('SELECT passwordHash FROM users WHERE email = %s AND id <> %s AND passwordHash IS NOT NULL', (person['email'], user_id))
			if not first or any(check_password_hash(row['passwordHash'], password) for row in cursor.fetchall()):
				return {'success': False, 'message': 'Someone with the same email already has that password. Set one by hand instead.'}

		cursor.execute('UPDATE users SET passwordHash = %s, mustChangePassword = 1 WHERE id = %s', (generate_password_hash(password), user_id))
		# Anywhere they were signed in is signed out.
		cursor.execute('DELETE FROM sessions WHERE userId = %s', (user_id,))
		connection.commit()
		return {'success': True, 'password': password}
	finally:
		connection.close()
