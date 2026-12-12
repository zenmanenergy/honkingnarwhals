import hashlib

from _Lib.Database import ConnectToDatabase


def hash_token(authorization):
	"""Takes an 'Authorization: Bearer <token>' value. Only the hash of a token is stored."""
	token = authorization.removeprefix('Bearer ').strip()
	return hashlib.sha256(token.encode('utf-8')).hexdigest() if token else None


def get_session(authorization):
	"""Returns the session row if the token is valid and not expired, otherwise None."""
	token_hash = hash_token(authorization)
	if not token_hash:
		return None
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute("SELECT sessions.id, sessions.userId FROM sessions JOIN users ON users.id = sessions.userId WHERE sessions.tokenHash = %s AND sessions.expiresAt > UTC_TIMESTAMP() AND users.isAdmin = 1 AND sessions.kind = 'admin'", (token_hash,))
		return cursor.fetchone()
	finally:
		connection.close()
