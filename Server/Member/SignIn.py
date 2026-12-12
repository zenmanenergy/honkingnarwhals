import hmac
import secrets

from Admin.GetSession import hash_token
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID

SESSION_DAYS = 90
MAX_TRIES = 5


def sign_in(email, code):
	"""Trades an emailed code for a member session. A member session never has admin rights."""
	email, code = email.strip().lower(), code.strip().replace(' ', '')
	failed = {'success': False, 'message': 'That code is wrong or has expired. Check the email, or ask for a new one.'}
	if not email or len(code) != 6 or not code.isdigit():
		return failed
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute(
			'SELECT loginCodes.id, loginCodes.userId, loginCodes.codeHash FROM loginCodes JOIN users ON users.id = loginCodes.userId '
			'WHERE users.email = %s AND loginCodes.expiresAt > UTC_TIMESTAMP() AND users.canSignIn = 1', (email,))
		for row in cursor.fetchall():
			# Count the guess before looking, so many guesses at once cannot slip past the limit.
			cursor.execute('UPDATE loginCodes SET tries = tries + 1 WHERE id = %s AND tries < %s', (row['id'], MAX_TRIES))
			if cursor.rowcount != 1 or not hmac.compare_digest(row['codeHash'], hash_token(row['userId'] + code)):
				continue
			cursor.execute('DELETE FROM loginCodes WHERE id = %s', (row['id'],))
			if cursor.rowcount != 1:
				continue
			token = secrets.token_urlsafe(32)
			cursor.execute(
				'INSERT INTO sessions (id, userId, tokenHash, kind, expiresAt) VALUES (%s, %s, %s, %s, UTC_TIMESTAMP() + INTERVAL %s DAY)',
				(NewUUID('SES'), row['userId'], hash_token(token), 'member', SESSION_DAYS))
			connection.commit()
			return {'success': True, 'token': token}
		connection.commit()
		return failed
	finally:
		connection.close()
