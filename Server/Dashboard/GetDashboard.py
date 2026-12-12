from datetime import timedelta

from Meeting.Clock import AsText, Now
from Meeting.GetMeeting import read_meeting
from Meeting.GetMeetings import add_regular_meetings, add_usual_answers
from Member.GetMember import get_member
from Schedule.KeyDates import read_dates
from Sprint.Sprints import summary
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

UPCOMING = ("SELECT id FROM meetings WHERE status <> 'cancelled' AND endsAt > %s AND startsAt < %s ORDER BY startsAt LIMIT 12")


def current_task(cursor, user_id):
	cursor.execute(
		"SELECT tasks.id, tasks.title, tasks.doneWhen, tasks.status, tasks.stuckReason FROM taskPeople JOIN tasks ON tasks.id = taskPeople.taskId "
		"WHERE taskPeople.userId = %s AND tasks.status <> 'done' "
		"ORDER BY CASE tasks.status WHEN 'doing' THEN 0 WHEN 'stuck' THEN 1 ELSE 2 END, tasks.priority LIMIT 1", (user_id,))
	return cursor.fetchone()


def lead_view(cursor, meetings):
	"""What a mentor or admin has to act on."""
	view = {}
	cursor.execute("SELECT id, title, status, stuckReason FROM tasks WHERE status IN ('stuck', 'check') ORDER BY priority LIMIT 20")
	waiting = cursor.fetchall()
	view['stuck'] = [t for t in waiting if t['status'] == 'stuck']
	view['check'] = [t for t in waiting if t['status'] == 'check']
	view['toConfirm'] = [{'id': m['id'], 'title': m['title'], 'startsAt': m['startsAt']} for m in meetings if m['status'] == 'suggested']
	cursor.execute("SELECT id, name, quantity FROM parts WHERE status = 'needed' ORDER BY createdAt LIMIT 20")
	view['parts'] = cursor.fetchall()

	since = str((Now() - timedelta(days=14)).date())
	cursor.execute('SELECT id, workDate FROM logs WHERE concern = 1 AND workDate >= %s ORDER BY workDate DESC', (since,))
	view['flags'] = [{'path': f"/log?log={row['id']}", 'label': f"Session log, {row['workDate']}"} for row in cursor.fetchall()]
	cursor.execute('SELECT id, title FROM ideas WHERE concern = 1 AND updatedAt >= %s ORDER BY updatedAt DESC', (since,))
	view['flags'] += [{'path': f"/ideas?idea={row['id']}", 'label': f"Idea chat: {row['title']}"} for row in cursor.fetchall()]

	cursor.execute(
		"SELECT users.firstName FROM users WHERE users.isStudent = 1 AND NOT EXISTS (SELECT 1 FROM taskPeople "
		"JOIN tasks ON tasks.id = taskPeople.taskId WHERE taskPeople.userId = users.id AND tasks.status <> 'done') ORDER BY users.firstName")
	view['noTask'] = [row['firstName'] for row in cursor.fetchall()]
	cursor.execute('SELECT status, COUNT(*) AS total FROM tasks GROUP BY status')
	view['counts'] = {row['status']: row['total'] for row in cursor.fetchall()}
	cursor.execute('SELECT id, workDate, summary FROM logs WHERE summary IS NOT NULL AND concern = 0 ORDER BY workDate DESC, updatedAt DESC LIMIT 3')
	view['logs'] = [{**row, 'workDate': str(row['workDate'])} for row in cursor.fetchall()]
	return view


def student_view(cursor, user_id):
	cursor.execute("SELECT id, title, status FROM ideas WHERE userId = %s ORDER BY updatedAt DESC LIMIT 3", (user_id,))
	return {'task': current_task(cursor, user_id), 'ideas': cursor.fetchall()}


def parent_view(cursor, member, meetings):
	"""Only this parent's own children. Flagged logs are left out."""
	children = []
	for child in member['children']:
		cursor.execute(
			'SELECT logs.id, logs.workDate, logs.summary FROM logs JOIN logPeople ON logPeople.logId = logs.id '
			'WHERE logPeople.userId = %s AND logs.summary IS NOT NULL AND logs.concern = 0 ORDER BY logs.workDate DESC LIMIT 2', (child['id'],))
		logs = [{**row, 'workDate': str(row['workDate'])} for row in cursor.fetchall()]
		children.append({'id': child['id'], 'firstName': child['firstName'], 'task': current_task(cursor, child['id']), 'logs': logs})
	soon = AsText(Now() + timedelta(days=14))
	need_adult = [{'id': m['id'], 'title': m['title'], 'startsAt': m['startsAt']} for m in meetings
		if m['startsAt'] < soon and not m['screenedAdults']]
	return {'children': children, 'needAdult': need_adult[:4]}


def get_dashboard(authorization):
	"""One page per person: a section for each role they hold."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		add_regular_meetings(cursor)
		add_usual_answers(cursor)
		connection.commit()
		now = Now()
		cursor.execute(UPCOMING, (str(now), str(now + timedelta(days=28))))
		meetings = [read_meeting(cursor, row['id']) for row in cursor.fetchall()]
		today = now.date()
		result = {'success': True, 'member': member, 'next': meetings[0] if meetings else None,
			'dates': [{'name': name, 'date': str(day), 'days': (day - today).days} for day, name in sorted(read_dates(cursor)) if day >= today][:4]}
		result['sprint'] = summary(cursor, member)
		if member['isMentor'] or member['isAdmin']:
			result['lead'] = lead_view(cursor, meetings)
		if member['isStudent']:
			result['student'] = student_view(cursor, member['id'])
		if member['isParent'] or member['children']:
			result['parent'] = parent_view(cursor, member, meetings)
		return result
	finally:
		connection.close()
