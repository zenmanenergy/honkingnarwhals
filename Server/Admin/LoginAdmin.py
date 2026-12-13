import secrets

from werkzeug.security import check_password_hash, generate_password_hash

from Admin.GetSession import hash_token
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID

SESSION_HOURS = 12

# Checked when the email is unknown, so both failures take about the same time.
DUMMY_HASH = generate_password_hash(secrets.token_hex(16))


def login_admin(email, password):
	"""Checks the password and starts a session."""
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT id, passwordHash, mustChangePassword FROM users WHERE email = %s AND isAdmin = 1 AND passwordHash IS NOT NULL', (email.strip().lower(),))
		admin = cursor.fetchone()
		matches = check_password_hash(admin['passwordHash'] if admin else DUMMY_HASH, password)
		if not admin or not matches:
			return {'success': False, 'message': 'Wrong email or password.'}
		if admin['mustChangePassword']:
			return {'success': False, 'message': 'That password is temporary. Use Team Sign In first to choose your own.'}

		token = secrets.token_urlsafe(32)
		cursor.execute('DELETE FROM sessions WHERE expiresAt <= UTC_TIMESTAMP()')
		cursor.execute(
			'INSERT INTO sessions (id, userId, tokenHash, kind, expiresAt) VALUES (%s, %s, %s, %s, UTC_TIMESTAMP() + INTERVAL %s HOUR)',
			(NewUUID('SES'), admin['id'], hash_token(token), 'admin', SESSION_HOURS)
		)
		connection.commit()
		return {'success': True, 'token': token}
	finally:
		connection.close()
