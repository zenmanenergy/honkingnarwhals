import hashlib

from _Lib.Database import ConnectToDatabase

SESSION_DAYS = 90


def hash_token(authorization):
	"""Takes an 'Authorization: Bearer <token>' value. Only the hash of a token is stored."""
	token = authorization.removeprefix('Bearer ').strip()
	return hashlib.sha256(token.encode('utf-8')).hexdigest() if token else None


def renew(cursor, connection, token_hash):
	"""Each use starts the 90 days again, so only someone who stays away is signed out. Writes at most once a day."""
	cursor.execute('UPDATE sessions SET expiresAt = UTC_TIMESTAMP() + INTERVAL %s DAY WHERE tokenHash = %s AND expiresAt < UTC_TIMESTAMP() + INTERVAL %s DAY',
		(SESSION_DAYS, token_hash, SESSION_DAYS - 1))
	if cursor.rowcount:
		connection.commit()


def get_session(authorization):
	"""The session, if the token belongs to an admin: signed in at /admin, or signed in the ordinary way
	and not currently viewing the site as another role. Otherwise None."""
	token_hash = hash_token(authorization)
	if not token_hash:
		return None
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute("SELECT sessions.id, sessions.userId FROM sessions JOIN users ON users.id = sessions.userId WHERE sessions.tokenHash = %s AND sessions.expiresAt > UTC_TIMESTAMP() AND users.isAdmin = 1 "
			"AND (sessions.kind = 'admin' OR (sessions.kind = 'member' AND users.canSignIn = 1 AND sessions.viewAs = ''))", (token_hash,))
		session = cursor.fetchone()
		if session:
			renew(cursor, connection, token_hash)
		return session
	finally:
		connection.close()
