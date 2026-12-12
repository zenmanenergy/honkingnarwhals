from Meeting.Clock import Now
from Member.GetMember import get_member
from Notify.Queue import queue
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

PAGES = ['/calendar', '/tasks', '/log', '/ideas']


def send_message(authorization, text, students, path):
	"""Mentors send a short note now. students is a comma-separated list, or 'coming' for the next session."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isMentor'] or member['isAdmin']):
		return {'success': False, 'message': 'Only a mentor or admin can send messages.'}
	text = text.strip()[:500]
	if not text or path not in PAGES:
		return {'success': False, 'message': 'Type a message.'}

	cursor, connection = ConnectToDatabase()
	try:
		if students == 'coming':
			cursor.execute("SELECT id FROM meetings WHERE status <> 'cancelled' AND endsAt >= %s ORDER BY startsAt LIMIT 1", (str(Now()),))
			meeting = cursor.fetchone()
			cursor.execute("SELECT users.id, users.firstName FROM rsvps JOIN users ON users.id = rsvps.userId "
				"WHERE rsvps.meetingId = %s AND rsvps.answer = 'coming' AND users.isStudent = 1", (meeting['id'] if meeting else '',))
			people = cursor.fetchall()
		else:
			people = []
			for user_id in students.split(',')[:100]:
				cursor.execute('SELECT id, firstName FROM users WHERE id = %s AND isStudent = 1', (user_id,))
				person = cursor.fetchone()
				if person:
					people.append(person)
		if not people:
			return {'success': False, 'message': 'Nobody is picked, or nobody is signed up for the next session.'}
		sent = queue(cursor, [person['id'] for person in people], text, path, kind='direct', urgent=True)
		connection.commit()
		return {'success': True, 'sent': len(sent), 'missed': [person['firstName'] for person in people if person['id'] not in sent]}
	finally:
		connection.close()
