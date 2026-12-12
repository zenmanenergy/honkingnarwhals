from Meeting.Clock import AsText, Now
from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def read_meeting(cursor, meeting_id):
	"""One meeting and its answers. First names only: students and parents see this."""
	cursor.execute('SELECT id, title, startsAt, endsAt, status, autoDate FROM meetings WHERE id = %s', (meeting_id,))
	meeting = cursor.fetchone()
	if not meeting:
		return None
	meeting['startsAt'] = AsText(meeting['startsAt'])
	meeting['endsAt'] = AsText(meeting['endsAt'])
	meeting['isRegular'] = meeting.pop('autoDate') is not None
	meeting['isPast'] = meeting['endsAt'] < AsText(Now())
	cursor.execute(
		'SELECT users.id AS userId, users.firstName, users.isStudent, users.isParent, users.isMentor, users.isAdmin, users.isScreened, rsvps.answer '
		'FROM rsvps JOIN users ON users.id = rsvps.userId WHERE rsvps.meetingId = %s ORDER BY users.firstName',
		(meeting_id,)
	)
	answers = cursor.fetchall()
	adults = [a for a in answers if a['answer'] == 'coming' and (a['isParent'] or a['isMentor'] or a['isAdmin'])]
	meeting['adults'] = len(adults)
	meeting['screenedAdults'] = sum(1 for a in adults if a['isScreened'])
	meeting['answers'] = [{'userId': a['userId'], 'firstName': a['firstName'], 'answer': a['answer'], 'isAdult': not a['isStudent']} for a in answers]
	return meeting


def get_meeting(authorization, meeting_id):
	if not get_member(authorization):
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		meeting = read_meeting(cursor, meeting_id)
		return {'success': True, 'meeting': meeting} if meeting else {'success': False, 'message': 'That meeting no longer exists.'}
	finally:
		connection.close()
