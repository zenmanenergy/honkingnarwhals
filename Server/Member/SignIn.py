import secrets

from werkzeug.security import check_password_hash, generate_password_hash

from Admin.GetSession import hash_token
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID

MINIMUM_PASSWORD = 8
MEMBER_DAYS = 90
ADMIN_HOURS = 12

# Checked when the email is unknown, so both failures take about the same time.
DUMMY_HASH = generate_password_hash(secrets.token_hex(16))


def failed(message, **more):
	return {'success': False, 'message': message, **more}


def sign_in(email, password, new_password=''):
	"""Checks the password and starts a session. A temporary password must be replaced first.
	A member session never has admin rights. An admin who is not set up as a member gets an admin session."""
	email = email.strip().lower()
	cursor, connection = ConnectToDatabase()
	try:
		# A parent and child may share an email, so the password picks the person.
		cursor.execute(
			'SELECT id, passwordHash, canSignIn, mustChangePassword FROM users '
			"WHERE email = %s AND email <> '' AND passwordHash IS NOT NULL AND (canSignIn = 1 OR isAdmin = 1)", (email,))
		people = cursor.fetchall()
		person = next((row for row in people if check_password_hash(row['passwordHash'], password)), None)
		if not people:
			check_password_hash(DUMMY_HASH, password)
		if not person:
			return failed('Wrong email or password.')

		if person['mustChangePassword']:
			if not new_password:
				return failed('Choose your own password to finish signing in.', mustChange=True)
			if len(new_password) < MINIMUM_PASSWORD:
				return failed(f'The new password needs at least {MINIMUM_PASSWORD} characters.', mustChange=True)
			if any(check_password_hash(row['passwordHash'], new_password) for row in people):
				return failed('Choose a different password.', mustChange=True)
			cursor.execute('UPDATE users SET passwordHash = %s, mustChangePassword = 0 WHERE id = %s', (generate_password_hash(new_password), person['id']))
			cursor.execute('DELETE FROM sessions WHERE userId = %s', (person['id'],))

		token = secrets.token_urlsafe(32)
		cursor.execute('DELETE FROM sessions WHERE expiresAt <= UTC_TIMESTAMP()')
		admin = not person['canSignIn']
		unit, length = ('HOUR', ADMIN_HOURS) if admin else ('DAY', MEMBER_DAYS)
		cursor.execute(
			f'INSERT INTO sessions (id, userId, tokenHash, kind, expiresAt) VALUES (%s, %s, %s, %s, UTC_TIMESTAMP() + INTERVAL %s {unit})',
			(NewUUID('SES'), person['id'], hash_token(token), 'admin' if admin else 'member', length))
		connection.commit()
		return {'success': True, 'token': token, 'admin': admin}
	finally:
		connection.close()
