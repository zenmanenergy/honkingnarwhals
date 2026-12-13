import os
import secrets

from werkzeug.security import check_password_hash, generate_password_hash

from Admin.GetSession import hash_token
from Member.SignIn import MINIMUM_PASSWORD
from Signup.Approver import not_approver
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID

LINK_DAYS = 14


def make_link(authorization, user_id):
	"""Admin only. A one-time link for someone who has no password yet. A new link replaces the old one."""
	refused = not_approver(authorization)
	if refused:
		return refused

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute("SELECT id FROM users WHERE id = %s AND canSignIn = 1 AND passwordHash IS NULL AND email <> '' AND isAdmin = 0", (user_id,))
		if not cursor.fetchone():
			return {'success': False, 'message': 'That person already has a password, or cannot sign in.'}
		token = secrets.token_urlsafe(32)
		cursor.execute('DELETE FROM passwordLinks WHERE userId = %s', (user_id,))
		cursor.execute('INSERT INTO passwordLinks (id, userId, tokenHash, expiresAt) VALUES (%s, %s, %s, UTC_TIMESTAMP() + INTERVAL %s DAY)',
			(NewUUID('PWL'), user_id, hash_token(token), LINK_DAYS))
		connection.commit()
		# After the # so the token never reaches a server log.
		return {'success': True, 'link': f"{os.getenv('SITE_URL', 'https://honkingnarwhals.com')}/welcome#{token}", 'days': LINK_DAYS}
	finally:
		connection.close()


def set_password(token, password):
	"""Public. The token is the proof of who this is."""
	if not MINIMUM_PASSWORD <= len(password) <= 200:
		return {'success': False, 'message': f'The password needs at least {MINIMUM_PASSWORD} characters.'}
	token_hash = hash_token(token)
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute(
			'SELECT users.id, users.email FROM passwordLinks JOIN users ON users.id = passwordLinks.userId '
			'WHERE passwordLinks.tokenHash = %s AND passwordLinks.expiresAt > UTC_TIMESTAMP() AND users.canSignIn = 1 AND users.passwordHash IS NULL', (token_hash,))
		person = cursor.fetchone() if token_hash else None
		if not person:
			return {'success': False, 'message': 'This link has been used or has expired. Ask a mentor for a new one.'}
		# People who share an email are told apart by their password.
		cursor.execute('SELECT passwordHash FROM users WHERE email = %s AND id <> %s AND passwordHash IS NOT NULL', (person['email'], person['id']))
		if any(check_password_hash(row['passwordHash'], password) for row in cursor.fetchall()):
			return {'success': False, 'message': 'Choose a different password.'}
		cursor.execute('UPDATE users SET passwordHash = %s, mustChangePassword = 0 WHERE id = %s', (generate_password_hash(password), person['id']))
		cursor.execute('DELETE FROM passwordLinks WHERE userId = %s', (person['id'],))
		connection.commit()
		return {'success': True, 'email': person['email']}
	finally:
		connection.close()
