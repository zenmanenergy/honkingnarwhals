import threading
from datetime import timedelta

from Log.RunLog import add_log_message, run_log
from Meeting.Clock import Now
from Member.GetMember import get_member
from _Lib.ClaudeLimit import over_limit
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID


def failed(message):
	return {'success': False, 'message': message}


def recent_meeting(cursor):
	"""The latest session that has started, or starts within an hour, in the last two days."""
	cursor.execute("SELECT id, title, startsAt FROM meetings WHERE status <> 'cancelled' AND startsAt <= %s AND startsAt >= %s ORDER BY startsAt DESC LIMIT 1",
		(str(Now() + timedelta(hours=1)), str(Now() - timedelta(days=2))))
	return cursor.fetchone()


def add_person(cursor, log_id, user_id):
	cursor.execute('INSERT IGNORE INTO logPeople (id, logId, userId) VALUES (%s, %s, %s)', (NewUUID('LPE'), log_id, user_id))


def send_log(authorization, log_id, text, students=''):
	"""An empty log_id starts a new log. students is a comma-separated list of who else is here.
	An empty text retries after an error."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isStudent'] or member['isMentor'] or member['isAdmin']):
		return failed('Students and mentors can write the log.')
	text = text.strip()[:2000]

	cursor, connection = ConnectToDatabase()
	try:
		if over_limit(cursor, member['id']):
			return failed('The daily limit for Claude is used up. Try again tomorrow.')
		if log_id:
			cursor.execute('SELECT status, CASE WHEN updatedAt < UTC_TIMESTAMP() - INTERVAL 5 MINUTE THEN 1 ELSE 0 END AS stale FROM logs WHERE id = %s', (log_id,))
			log = cursor.fetchone()
			if not log:
				return failed('That log no longer exists.')
			if not text and log['status'] not in ('error', 'thinking'):
				return failed('Type something first.')
			# One update, so two phones sending at once cannot both start Claude.
			cursor.execute("UPDATE logs SET status = 'thinking', choices = NULL, updatedAt = UTC_TIMESTAMP() WHERE id = %s "
				"AND (status <> 'thinking' OR updatedAt < UTC_TIMESTAMP() - INTERVAL 5 MINUTE)", (log_id,))
			if cursor.rowcount != 1:
				return failed('Claude is still replying. Send that again in a moment.')
		else:
			if not text:
				return failed('Type something first.')
			meeting = recent_meeting(cursor)
			log_id = NewUUID('LOG')
			cursor.execute("INSERT INTO logs (id, meetingId, workDate, status) VALUES (%s, %s, %s, 'thinking')",
				(log_id, meeting['id'] if meeting else None, str(meeting['startsAt'])[:10] if meeting else str(Now().date())))

		if member['isStudent']:
			add_person(cursor, log_id, member['id'])
		for student_id in students.split(',')[:20]:
			cursor.execute('SELECT id FROM users WHERE id = %s AND isStudent = 1', (student_id,))
			if cursor.fetchone():
				add_person(cursor, log_id, student_id)
		if text:
			add_log_message(cursor, log_id, 'student', text, member['id'])
		connection.commit()
	finally:
		connection.close()

	threading.Thread(target=run_log, args=(log_id,), daemon=True).start()
	return {'success': True, 'id': log_id}
