import json
import logging
from datetime import date, timedelta

from Meeting.Clock import AsText, Now
from Meeting.GetMeeting import read_meeting
from Meeting.GetMeetings import add_regular_meetings, add_usual_answers
from _Lib.Claude import ReviewClaude
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID

logger = logging.getLogger('honkingnarwhals')


def read_team(cursor):
	"""The schedule and task list as text, plus the task ids behind each task number. Counts only: no names."""
	add_regular_meetings(cursor)
	add_usual_answers(cursor)
	cursor.execute('SELECT name, value FROM settings')
	settings = {row['name']: row['value'] for row in cursor.fetchall()}
	lines = [f"Now: {Now():%A %Y-%m-%d %H:%M}",
		f"Robot and shop: {settings.get('robot', 'not described')}",
		f"Season priorities: {settings.get('priorities', 'not set')}", '', 'Meetings in the next 8 weeks:']

	cursor.execute("SELECT id FROM meetings WHERE status <> 'cancelled' AND startsAt >= %s AND startsAt < %s ORDER BY startsAt",
		(str(Now()), str(Now() + timedelta(weeks=8))))
	for row in cursor.fetchall():
		meeting = read_meeting(cursor, row['id'])
		students = sum(1 for a in meeting['answers'] if a['answer'] == 'coming' and not a['isAdult'])
		lines.append(f"{meeting['startsAt']} to {meeting['endsAt'][11:]} [{meeting['status']}] {meeting['title']} - "
			f"students coming: {students}, adults: {meeting['adults']}, screened adults: {meeting['screenedAdults']}")

	cursor.execute('SELECT COUNT(*) AS n FROM users WHERE isStudent = 1')
	lines += ['', f"Students on the team: {cursor.fetchone()['n']}"]
	cursor.execute('SELECT skills.skill, COUNT(*) AS n FROM skills JOIN users ON users.id = skills.userId WHERE users.isStudent = 1 GROUP BY skills.skill')
	lines.append('Students holding each sign-off: ' + (', '.join(f"{r['skill']} {r['n']}" for r in cursor.fetchall()) or 'none recorded'))

	cursor.execute("SELECT * FROM tasks ORDER BY CASE WHEN status = 'done' THEN 1 ELSE 0 END, priority LIMIT 150")
	tasks = cursor.fetchall()
	numbers = {task['id']: number for number, task in enumerate(tasks, 1)}
	cursor.execute('SELECT taskId, waitsOnId FROM taskWaits')
	waits = {}
	for row in cursor.fetchall():
		if row['waitsOnId'] in numbers:
			waits.setdefault(row['taskId'], []).append(numbers[row['waitsOnId']])
	cursor.execute('SELECT taskId, COUNT(*) AS n FROM taskPeople GROUP BY taskId')
	people = {row['taskId']: row['n'] for row in cursor.fetchall()}

	lines += ['', 'Tasks, in priority order:']
	for task in tasks:
		lines.append(f"{numbers[task['id']]}. {task['title']} [{task['status']}{' - ' + task['stuckReason'] if task['stuckReason'] else ''}]"
			f" subsystem={task['subsystem'] or '-'} skill={task['skill'] or '-'} due={task['dueDate'] or '-'} hours={task['hours'] or '-'}"
			f" people={people.get(task['id'], 0)}/{task['peopleNeeded']} waitsOn={waits.get(task['id'], [])}")
	lines += ['', f"Key dates: {settings.get('dates', 'not set')}"]
	cursor.execute("SELECT name, quantity, status FROM parts WHERE status IN ('needed', 'ordered') ORDER BY createdAt LIMIT 40")
	lines.append('Parts not here yet: ' + (', '.join(f"{r['name']} x{r['quantity']} ({r['status']})" for r in cursor.fetchall()) or 'none'))
	cursor.execute('SELECT workDate, summary FROM logs WHERE summary IS NOT NULL AND concern = 0 ORDER BY workDate DESC LIMIT 8')
	lines += ['', 'Recent session summaries:']
	lines += [f"{row['workDate']}: {row['summary'][:800]}" for row in cursor.fetchall()]
	return '\n'.join(lines), [task['id'] for task in tasks]


def clean(item, ids):
	"""Turns one suggestion into (kind, action). Anything that does not check out becomes plain advice."""
	kind = item.get('kind')
	try:
		if kind in ('top', 'due'):
			number = item['task']
			if not 1 <= number <= len(ids):
				raise ValueError
			action = {'id': ids[number - 1]}
			if kind == 'due':
				action['due'] = date.fromisoformat(item['due']).isoformat()
			return kind, action
		if kind == 'add_task' and item['taskTitle'].strip():
			return kind, {key: item.get(key, '') for key in ('subsystem', 'details', 'skill')} | {'title': item['taskTitle'].strip()}
		if kind == 'meeting':
			return kind, {'title': (item.get('taskTitle') or item['title']).strip()[:200], 'start': AsText(item['start']), 'end': AsText(item['end'])}
	except (KeyError, TypeError, ValueError, AttributeError):
		pass
	return 'advice', {}


def set_state(cursor, state):
	cursor.execute("DELETE FROM settings WHERE name IN ('review', 'reviewAt')")
	cursor.execute('INSERT INTO settings (name, value) VALUES (%s, %s)', ('review', state))
	cursor.execute('INSERT INTO settings (name, value) VALUES (%s, %s)', ('reviewAt', AsText(Now())))


def run_review():
	"""Replaces the saved suggestions. Returns how many there are, or None if it failed."""
	try:
		cursor, connection = ConnectToDatabase()
		try:
			data, ids = read_team(cursor)
			connection.commit()
		finally:
			connection.close()

		items = ReviewClaude(data)[:6]

		cursor, connection = ConnectToDatabase()
		try:
			cursor.execute('DELETE FROM suggestions')
			for position, item in enumerate(items, 1):
				kind, action = clean(item, ids)
				cursor.execute('INSERT INTO suggestions (id, position, kind, title, reason, action) VALUES (%s, %s, %s, %s, %s, %s)',
					(NewUUID('SUG'), position, kind, str(item.get('title', ''))[:200], str(item.get('reason', ''))[:1000], json.dumps(action)))
			set_state(cursor, 'ready')
			connection.commit()
			return len(items)
		finally:
			connection.close()
	except Exception:
		logger.exception('Claude review failed')
		cursor, connection = ConnectToDatabase()
		try:
			set_state(cursor, 'error')
			connection.commit()
		finally:
			connection.close()
		return None
