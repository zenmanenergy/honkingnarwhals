from datetime import timedelta

from Meeting.Clock import AsText, Nice, Now
from Meeting.GetMeeting import read_meeting
from Member.GetMember import get_member
from Notify.Queue import mentor_ids, parent_ids, queue
from Task.AssignTask import assign_task
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID

ANSWERS = ('coming', 'maybe', 'cant')


def save_rsvp(authorization, meeting_id, user_id, answer):
	"""People answer for themselves, parents also for their children, admins for anyone."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	return save_rsvp_for(member, meeting_id, user_id, answer)


def save_rsvp_for(member, meeting_id, user_id, answer):
	"""The same, for someone already identified (used by the route above)."""
	allowed = [member['id']] + [child['id'] for child in member['children']]
	if not member['isAdmin'] and user_id not in allowed:
		return {'success': False, 'message': 'You can only answer for yourself or your children.'}
	if answer not in ANSWERS:
		return {'success': False, 'message': 'Unknown answer.'}

	cursor, connection = ConnectToDatabase()
	try:
		meeting = read_meeting(cursor, meeting_id)
		if not meeting or meeting['isPast'] or meeting['status'] == 'cancelled':
			return {'success': False, 'message': 'That meeting is not open for answers.'}
		cursor.execute('SELECT id FROM rsvps WHERE meetingId = %s AND userId = %s', (meeting_id, user_id))
		existing = cursor.fetchone()
		if existing:
			cursor.execute('UPDATE rsvps SET answer = %s WHERE id = %s', (answer, existing['id']))
		else:
			cursor.execute('INSERT INTO rsvps (id, meetingId, userId, answer) VALUES (%s, %s, %s, %s)', (NewUUID('RSV'), meeting_id, user_id, answer))
		# A suggested session that loses its last adult needs confirming again. Regular Fridays are left alone.
		after = read_meeting(cursor, meeting_id)
		if not meeting['isRegular'] and after['adults'] == 0:
			cursor.execute("UPDATE meetings SET status = 'suggested' WHERE id = %s", (meeting_id,))
		# The last adult just dropped out: tell the students coming, and ask other adults.
		if meeting['adults'] and not after['adults']:
			soon = meeting['startsAt'] <= AsText(Now() + timedelta(days=1))
			path, when = f'/calendar?meeting={meeting_id}', Nice(meeting['startsAt'])
			students = [a['userId'] for a in after['answers'] if a['answer'] == 'coming' and not a['isAdult']]
			if students:
				queue(cursor, students, f'no adult is signed up now for {when}', path, kind='schedule', urgent=soon)
				for adult in set(parent_ids(cursor) + mentor_ids(cursor)) - {member['id']}:
					queue(cursor, [adult], f'can you be the adult on {when}?', path, kind='schedule', urgent=soon)
		assigned = None
		if answer == 'coming' and meeting['startsAt'] <= AsText(Now() + timedelta(days=7)):
			assigned = assign_task(cursor, user_id, actor=member['id'])
		connection.commit()
		return {'success': True, 'task': assigned['title'] if assigned else None}
	finally:
		connection.close()
