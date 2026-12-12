import json
from datetime import timedelta

from Log.SendLog import recent_meeting
from Meeting.Clock import Now
from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def read_people(cursor, log_id):
	cursor.execute('SELECT users.id, users.firstName FROM logPeople JOIN users ON users.id = logPeople.userId WHERE logPeople.logId = %s ORDER BY users.firstName', (log_id,))
	return cursor.fetchall()


def get_logs(authorization):
	"""Recent summaries for everyone signed in, and who could join a new log."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT logs.id, logs.workDate, logs.status, logs.summary, meetings.title, logs.concern FROM logs '
			'LEFT JOIN meetings ON meetings.id = logs.meetingId ORDER BY logs.workDate DESC, logs.updatedAt DESC LIMIT 40')
		logs = cursor.fetchall()
		for log in logs:
			log['workDate'] = str(log['workDate'])
			log['people'] = read_people(cursor, log['id'])
			# A flagged log is for mentors and the students in it.
			if log.pop('concern') and not (member['isMentor'] or member['isAdmin'] or any(p['id'] == member['id'] for p in log['people'])):
				log['summary'] = None
		cursor.execute('SELECT id, firstName FROM users WHERE isStudent = 1 ORDER BY firstName')
		students = cursor.fetchall()
		meeting = recent_meeting(cursor)
		return {'success': True, 'logs': logs, 'students': students,
			'meeting': {'title': meeting['title'], 'date': str(meeting['startsAt'])[:10]} if meeting else None}
	finally:
		connection.close()


def get_log(authorization, log_id):
	"""The chat is shown to mentors, the students in it, and any student while it is recent enough to join."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT id, workDate, status, summary, nextSteps, choices, concern FROM logs WHERE id = %s', (log_id,))
		log = cursor.fetchone()
		if not log:
			return {'success': False, 'message': 'That log no longer exists.'}
		log['workDate'] = str(log['workDate'])
		log['people'] = read_people(cursor, log_id)
		log['mine'] = any(person['id'] == member['id'] for person in log['people'])
		lead = member['isMentor'] or member['isAdmin']
		log['messages'] = []
		flagged = log.pop('concern')
		if flagged and not (log['mine'] or lead):
			log['summary'], log['nextSteps'], log['choices'] = None, None, None
		joinable = not flagged and member['isStudent'] and log['workDate'] >= str((Now() - timedelta(days=2)).date())
		if log['mine'] or lead or joinable:
			cursor.execute('SELECT logMessages.role, logMessages.body, users.firstName FROM logMessages LEFT JOIN users ON users.id = logMessages.userId '
				'WHERE logMessages.logId = %s ORDER BY logMessages.seq', (log_id,))
			log['messages'] = cursor.fetchall()
		for key in ('nextSteps', 'choices'):
			log[key] = json.loads(log[key]) if log[key] else []
		return {'success': True, 'log': log}
	finally:
		connection.close()
