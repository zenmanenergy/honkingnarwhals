from Chat.Channels import CHANNELS, is_lead, member_ids
from Chat.Private import access, label, parents_of
from Member.GetMember import get_member
from Notify.Queue import ACTIVE, has_app
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def get_seen(authorization, channel):
	"""For mentors: who has seen the newest message, and who could not have been told about it."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not is_lead(member):
		return {'success': False, 'message': 'Only mentors can see that.'}
	cursor, connection = ConnectToDatabase()
	try:
		private = access(cursor, member, channel)
		if private:
			ids = list(private['ids'])
			for student_id in private['ids']:
				ids += [parent['id'] for parent in parents_of(cursor, student_id) if parent['id'] not in ids]
		elif channel in CHANNELS:
			ids = member_ids(cursor, channel)
		else:
			return {'success': False, 'message': 'You are not in that chat.'}
		cursor.execute('SELECT userId, sentAt FROM chatMessages WHERE channel = %s ORDER BY sentAt DESC LIMIT 1', (channel,))
		last = cursor.fetchone()
		people = []
		for user_id in ids if last else []:
			cursor.execute(f'SELECT firstName, lastName FROM users WHERE users.id = %s AND {ACTIVE}', (user_id,))
			user = cursor.fetchone()
			if not user or user_id == last['userId']:
				continue
			cursor.execute('SELECT readAt FROM chatReads WHERE userId = %s AND channel = %s', (user_id, channel))
			read = cursor.fetchone()
			people.append({'name': label(user), 'seen': bool(read and read['readAt'] >= last['sentAt']), 'app': has_app(cursor, user_id)})
		return {'success': True, 'people': sorted(people, key=lambda one: one['name'])}
	finally:
		connection.close()
