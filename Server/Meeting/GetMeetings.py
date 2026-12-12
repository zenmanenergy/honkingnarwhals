from datetime import datetime, time, timedelta

from Meeting.Clock import AsText, Now
from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID

# The regular meeting: Friday 5-7 PM, filled in this many weeks ahead.
WEEKDAY = 4
STARTS = time(17, 0)
ENDS = time(19, 0)
WEEKS_AHEAD = 12


def add_regular_meetings(cursor):
	"""autoDate is unique, so a meeting is created once. A cancelled one stays cancelled."""
	today = Now().date()
	first = today + timedelta(days=(WEEKDAY - today.weekday()) % 7)
	for week in range(WEEKS_AHEAD):
		day = first + timedelta(weeks=week)
		cursor.execute(
			'INSERT IGNORE INTO meetings (id, title, startsAt, endsAt, status, autoDate) VALUES (%s, %s, %s, %s, %s, %s)',
			(NewUUID('MTG'), 'Team meeting', str(datetime.combine(day, STARTS)), str(datetime.combine(day, ENDS)), 'confirmed', str(day))
		)


def add_usual_answers(cursor):
	"""Students who usually come on Fridays are marked coming unless they have answered."""
	cursor.execute(
		'SELECT meetings.id AS meetingId, users.id AS userId FROM meetings JOIN users ON users.usuallyFridays = 1 AND users.isStudent = 1 '
		'LEFT JOIN rsvps ON rsvps.meetingId = meetings.id AND rsvps.userId = users.id '
		"WHERE meetings.autoDate IS NOT NULL AND meetings.status <> 'cancelled' AND meetings.startsAt >= %s AND rsvps.id IS NULL",
		(str(Now()),)
	)
	for row in cursor.fetchall():
		cursor.execute('INSERT IGNORE INTO rsvps (id, meetingId, userId, answer) VALUES (%s, %s, %s, %s)',
			(NewUUID('RSV'), row['meetingId'], row['userId'], 'coming'))


def get_meetings(authorization, start='', end=''):
	"""Meetings that start in [start, end), for the calendar."""
	if not get_member(authorization):
		return LoggedOut()

	cursor, connection = ConnectToDatabase()
	try:
		add_regular_meetings(cursor)
		add_usual_answers(cursor)
		connection.commit()
		cursor.execute(
			'SELECT id, title, startsAt, endsAt, status FROM meetings WHERE startsAt >= %s AND startsAt < %s ORDER BY startsAt LIMIT 500',
			(start[:10] or '1970-01-01', end[:10] or '2100-01-01')
		)
		meetings = cursor.fetchall()
		for meeting in meetings:
			meeting['startsAt'] = AsText(meeting['startsAt'])
			meeting['endsAt'] = AsText(meeting['endsAt'])
		return {'success': True, 'meetings': meetings}
	finally:
		connection.close()
