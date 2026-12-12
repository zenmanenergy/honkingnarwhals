import logging

from Member.GetMember import get_member
from Schedule.KeyDates import read_dates
from Sprint.Sprints import latest
from _Lib.Claude import PlanSprint
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

logger = logging.getLogger('honkingnarwhals')


def propose(authorization):
	"""A suggested goal and task list for the mentor to change or accept. Nothing is saved."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isMentor'] or member['isAdmin']):
		return {'success': False, 'message': 'Only mentors can start a sprint.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute("SELECT id, title, status, subsystem, priority, dueDate FROM tasks WHERE status <> 'done' ORDER BY priority LIMIT 60")
		tasks = cursor.fetchall()
		cursor.execute('SELECT COUNT(*) AS n FROM users WHERE isStudent = 1')
		students = cursor.fetchone()['n']
		dates = '; '.join(f'{name} {when}' for when, name in sorted(read_dates(cursor)))
		last = latest(cursor)
	finally:
		connection.close()
	if not tasks:
		return {'success': False, 'message': 'There are no open tasks yet. Add some on the Tasks page first.'}

	lines = [f"{n}. {t['title']} ({t['status']}, {t['subsystem']}{', due ' + str(t['dueDate']) if t['dueDate'] else ''})" for n, t in enumerate(tasks, 1)]
	data = f'Students: {students}\nKey dates: {dates}\nLast sprint review: {(last or {}).get("review") or "none"}\nOpen tasks, most important first:\n' + '\n'.join(lines)
	goal, chosen, note = '', [], ''
	try:
		plan = PlanSprint(data)
		goal = str(plan.get('goal', ''))[:300]
		chosen = [n for n in plan.get('tasks', []) if isinstance(n, int) and 1 <= n <= len(tasks)]
	except Exception:
		logger.exception('Sprint proposal failed')
	if not chosen:
		chosen, note = range(1, min(len(tasks), max(students, 4)) + 1), 'Claude could not suggest one, so these are the top tasks. Write the goal yourself.'
	picked = {tasks[n - 1]['id'] for n in chosen}
	return {'success': True, 'goal': goal, 'note': note,
		'tasks': [{'id': t['id'], 'title': t['title'], 'picked': t['id'] in picked} for t in tasks]}
