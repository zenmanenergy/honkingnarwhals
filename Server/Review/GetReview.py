from datetime import timedelta

from Member.GetMember import get_member
from Meeting.Clock import AsText, Now
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def read_state(cursor):
	"""'', 'thinking', 'ready' or 'error', and when. A run older than 5 minutes is treated as failed."""
	cursor.execute("SELECT name, value FROM settings WHERE name IN ('review', 'reviewAt')")
	values = {row['name']: row['value'] for row in cursor.fetchall()}
	state, at = values.get('review', ''), values.get('reviewAt', '')
	if state == 'thinking' and at < AsText(Now() - timedelta(minutes=5)):
		state = 'error'
	return state, at


def get_review(authorization):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isMentor'] or member['isAdmin']):
		return {'success': False, 'message': 'Only a mentor or admin can see suggestions.'}
	cursor, connection = ConnectToDatabase()
	try:
		state, at = read_state(cursor)
		cursor.execute('SELECT id, kind, title, reason, action, status FROM suggestions ORDER BY position')
		return {'success': True, 'state': state, 'at': at, 'suggestions': cursor.fetchall()}
	finally:
		connection.close()
