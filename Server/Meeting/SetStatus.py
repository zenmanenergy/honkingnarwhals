from Meeting.GetMeeting import read_meeting
from datetime import timedelta

from Meeting.Clock import AsText, Nice, Now
from Member.GetMember import get_member
from Notify.Queue import queue
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def set_status(authorization, meeting_id, status):
	"""Students, mentors and admins confirm (needs one parent or mentor coming). Mentors and admins cancel."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	lead = member['isMentor'] or member['isAdmin']
	if status == 'confirmed' and not (lead or member['isStudent']):
		return {'success': False, 'message': 'A student or mentor confirms sessions.'}
	if status == 'cancelled' and not lead:
		return {'success': False, 'message': 'Only a mentor or admin can cancel.'}
	if status not in ('confirmed', 'cancelled'):
		return {'success': False, 'message': 'Unknown status.'}

	cursor, connection = ConnectToDatabase()
	try:
		meeting = read_meeting(cursor, meeting_id)
		if not meeting or meeting['isPast']:
			return {'success': False, 'message': 'That meeting can no longer be changed.'}
		if status == 'confirmed':
			if meeting['status'] == 'cancelled' and not lead:
				return {'success': False, 'message': 'This session was cancelled.'}
			if not meeting['isRegular'] and meeting['adults'] == 0:
				return {'success': False, 'message': 'A parent or mentor needs to sign up first.'}
		cursor.execute('UPDATE meetings SET status = %s WHERE id = %s', (status, meeting_id))
		if status != meeting['status']:
			people = [a['userId'] for a in meeting['answers'] if a['answer'] in ('coming', 'maybe')]
			queue(cursor, people, f"{status}: {meeting['title']}, {Nice(meeting['startsAt'])}", f'/calendar?meeting={meeting_id}', skip=member['id'],
				kind='schedule', urgent=status == 'cancelled' and meeting['startsAt'] <= AsText(Now() + timedelta(days=1)))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
