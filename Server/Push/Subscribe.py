import re
from urllib.parse import urlsplit

from Admin.GetSession import hash_token
from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID

# The server posts to whatever address a browser gives it, so only real push services are accepted.
PUSH_HOSTS = ('.push.apple.com', 'fcm.googleapis.com', '.push.services.mozilla.com', '.notify.windows.com')
KEY = re.compile(r'^[A-Za-z0-9_+/=-]{10,100}$')


def allowed(endpoint):
	try:
		parts = urlsplit(endpoint)
		host = parts.hostname or ''
		port = parts.port
	except ValueError:
		return False
	if parts.scheme != 'https' or port not in (None, 443) or parts.username or len(endpoint) > 700 or '\\' in endpoint:
		return False
	return any(host.endswith(name) if name.startswith('.') else host == name for name in PUSH_HOSTS)


def subscribe(authorization, endpoint, p256dh, auth):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not allowed(endpoint) or not KEY.match(p256dh) or not KEY.match(auth) or len(auth) > 40:
		return {'success': False, 'message': 'This browser cannot receive notifications.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM pushSubscriptions WHERE userId = %s AND endpointHash = %s', (member['id'], hash_token(endpoint)))
		cursor.execute('INSERT INTO pushSubscriptions (id, userId, endpoint, endpointHash, p256dh, auth) VALUES (%s, %s, %s, %s, %s, %s)',
			(NewUUID('PSH'), member['id'], endpoint, hash_token(endpoint), p256dh, auth))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()


def unsubscribe(authorization, endpoint):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM pushSubscriptions WHERE userId = %s AND endpointHash = %s', (member['id'], hash_token(endpoint)))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
