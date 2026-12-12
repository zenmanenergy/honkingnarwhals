from Chat.Channels import is_lead
from Member.GetMember import get_member
from Notify.Queue import has_app, queue
from Setup.Record import app_row
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def send_check(authorization, user_id):
	"""Sends a notification that the person taps to prove it reaches them. user_id may be 'all'."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not is_lead(member):
		return {'success': False, 'message': 'Only mentors can do that.'}
	cursor, connection = ConnectToDatabase()
	try:
		if user_id == 'all':
			cursor.execute('SELECT id FROM users')
			ids = [row['id'] for row in cursor.fetchall()]
		else:
			ids = [user_id]
		ids = [one for one in ids if one != member['id'] and has_app(cursor, one)]
		for one in ids:
			app_row(cursor, one)
			cursor.execute('UPDATE appStatus SET askedAt = UTC_TIMESTAMP(), confirmedAt = NULL WHERE userId = %s', (one,))
		queue(cursor, ids, 'tap this to show your notifications work.', '/confirm', kind='direct', email=False)
		connection.commit()
		return {'success': True, 'message': f'Check sent to {len(ids)}. Between 21:00 and 07:00 it arrives in the morning.'}
	finally:
		connection.close()
