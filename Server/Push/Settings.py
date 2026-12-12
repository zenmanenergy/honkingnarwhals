import os

from Member.GetMember import get_member
from Notify.Queue import MUTABLE, has_app, queue
from Setup.Record import app_row
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID


def get_status(authorization):
	"""The key a browser needs to subscribe, and your settings. Mentors also get the students to message."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		ready = os.getenv('VAPID_PRIVATE_KEY') and os.getenv('VAPID_PUBLIC_KEY')
		result = {'success': True, 'publicKey': os.getenv('VAPID_PUBLIC_KEY', '') if ready else '', 'students': []}
		cursor.execute('SELECT kind FROM notifyMutes WHERE userId = %s', (member['id'],))
		result['muted'] = [row['kind'] for row in cursor.fetchall()]
		if member['isMentor'] or member['isAdmin']:
			cursor.execute('SELECT id, firstName FROM users WHERE isStudent = 1 ORDER BY firstName')
			result['students'] = [{**row, 'hasApp': has_app(cursor, row['id'])} for row in cursor.fetchall()]
		return result
	finally:
		connection.close()


def set_mute(authorization, kind, muted):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if kind not in MUTABLE:
		return {'success': False, 'message': 'Those messages cannot be turned off.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM notifyMutes WHERE userId = %s AND kind = %s', (member['id'], kind))
		if muted == '1':
			cursor.execute('INSERT INTO notifyMutes (id, userId, kind) VALUES (%s, %s, %s)', (NewUUID('MUT'), member['id'], kind))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()


def send_test(authorization):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		if not has_app(cursor, member['id']):
			return {'success': False, 'message': 'Turn notifications on first.'}
		queue(cursor, [member['id']], 'notifications are working.', '/dashboard', kind='direct', urgent=True)
		connection.commit()
		return {'success': True}
	finally:
		connection.close()


def mark_seen(authorization, installed=''):
	"""The app was opened, so the number on its icon starts again."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute("UPDATE notices SET seen = 1 WHERE userId = %s AND status <> 'new'", (member['id'],))
		app_row(cursor, member['id'])
		cursor.execute('UPDATE appStatus SET openedAt = UTC_TIMESTAMP(), installed = GREATEST(installed, %s) WHERE userId = %s', (1 if installed == '1' else 0, member['id']))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
