from datetime import datetime, timedelta

from Meeting.Clock import FORMAT, Nice, Now
from Member.GetMember import get_member
from Notify.Queue import mentor_ids, parent_ids, queue
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID


def suggest_meeting(authorization, title, start, end):
	"""Any signed-in person can suggest a work session, and is marked as coming."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()

	title = title.strip()
	try:
		starts = datetime.strptime(start, FORMAT)
		ends = datetime.strptime(end, FORMAT)
	except ValueError:
		return {'success': False, 'message': 'Pick a date, a start time and an end time.'}
	if not title or len(title) > 200:
		return {'success': False, 'message': 'Say what you want to work on (up to 200 characters).'}
	if starts < Now():
		return {'success': False, 'message': 'Pick a time in the future.'}
	if not timedelta() < ends - starts <= timedelta(hours=12):
		return {'success': False, 'message': 'The end must be after the start, within 12 hours.'}

	cursor, connection = ConnectToDatabase()
	try:
		meeting_id = NewUUID('MTG')
		cursor.execute('INSERT INTO meetings (id, title, startsAt, endsAt, createdBy) VALUES (%s, %s, %s, %s, %s)',
			(meeting_id, title, str(starts), str(ends), member['id']))
		cursor.execute('INSERT INTO rsvps (id, meetingId, userId, answer) VALUES (%s, %s, %s, %s)',
			(NewUUID('RSV'), meeting_id, member['id'], 'coming'))
		path, when = f'/calendar?meeting={meeting_id}', Nice(starts)
		cursor.execute('SELECT id FROM users WHERE isStudent = 1')
		students = [row['id'] for row in cursor.fetchall()]
		# Ask parents and mentors when a new work day has no adult yet.
		needs_adult = not (member['isParent'] or member['isMentor'] or member['isAdmin'])
		adults = parent_ids(cursor) + mentor_ids(cursor) if needs_adult else []
		for person in set(students + adults) - {member['id']}:
			text = f'a work day needs an adult: {title}, {when}' if person in adults else f'new work day suggested: {title}, {when}. Coming?'
			queue(cursor, [person], text, path, kind='schedule')
		connection.commit()
		return {'success': True, 'id': meeting_id}
	finally:
		connection.close()
