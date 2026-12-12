from datetime import date

from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.Skills import SKILLS
from _Lib.UUID import NewUUID

# Titles match the step folders in community/easyswerve-python/examples. Each waits on the one before.
SWERVE_STEPS = [
	('00_00', 'robot settings'), ('00_01', ''), ('00_02', ''), ('00_03', 'steer one by one'), ('00_04', 'zero steering'),
	('00_05', 'steering angles'), ('00_06', 'drive one by one'), ('00_07', 'Ziegler-Nichols tuning'), ('00_08', 'autotune drive'),
	('00_09', 'gyro check'), ('00_10', 'wheel diameter'), ('00_11', '')
]


def next_priority(cursor):
	cursor.execute('SELECT COALESCE(MAX(priority), 0) + 1 AS n FROM tasks')
	return cursor.fetchone()['n']


def add_task(cursor, task, priority, idea_id=None):
	"""Inserts one task from a dictionary and returns its id."""
	task_id = NewUUID('TSK')
	cursor.execute(
		'INSERT INTO tasks (id, ideaId, title, subsystem, details, doneWhen, skill, parts, hours, priority, peopleNeeded) '
		'VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)',
		(task_id, idea_id, str(task['title'])[:200], str(task.get('subsystem', ''))[:50], str(task.get('details', ''))[:5000],
			str(task.get('doneWhen', ''))[:500], task.get('skill') if task.get('skill') in SKILLS else '',
			str(task.get('parts', ''))[:500], task.get('hours'), priority, 2 if task.get('peopleNeeded') == 2 else 1))
	return task_id


def add_wait(cursor, task_id, waits_on):
	cursor.execute('INSERT INTO taskWaits (id, taskId, waitsOnId) VALUES (%s, %s, %s)', (NewUUID('WAI'), task_id, waits_on))


def save_task(authorization, action, task_id='', title='', skill='', due=''):
	"""Mentors and admins: add, edit, delete, up, down, top, swerve."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isMentor'] or member['isAdmin']):
		return {'success': False, 'message': 'Only a mentor or admin can change the task list.'}

	title = title.strip()[:200]
	cursor, connection = ConnectToDatabase()
	try:
		if action == 'add' and title:
			add_task(cursor, {'title': title, 'skill': skill}, next_priority(cursor))
		elif action == 'swerve':
			previous = None
			start = next_priority(cursor)
			for number, (step, name) in enumerate(SWERVE_STEPS):
				current = add_task(cursor, {'title': f'Swerve setup {step} {name}'.strip(), 'subsystem': 'Drivetrain',
					'details': f'Open examples/{step}... in community/easyswerve-python and follow its README.',
					'doneWhen': 'The result the README says to expect is what you see.', 'peopleNeeded': 2}, start + number)
				if previous:
					add_wait(cursor, current, previous)
				previous = current
		elif action == 'edit' and title:
			try:
				due_date = date.fromisoformat(due).isoformat() if due else None
			except ValueError:
				return {'success': False, 'message': 'That due date is not valid.'}
			cursor.execute('UPDATE tasks SET title = %s, skill = %s, dueDate = %s WHERE id = %s',
				(title, skill if skill in SKILLS else '', due_date, task_id))
		elif action == 'delete':
			cursor.execute('DELETE FROM tasks WHERE id = %s', (task_id,))
		elif action in ('up', 'down', 'top'):
			cursor.execute("SELECT id FROM tasks WHERE status <> 'done' ORDER BY priority, id")
			order = [row['id'] for row in cursor.fetchall()]
			if task_id not in order:
				return {'success': False, 'message': 'That task cannot be moved.'}
			index = order.index(task_id)
			order.pop(index)
			order.insert({'up': max(index - 1, 0), 'down': index + 1, 'top': 0}[action], task_id)
			for priority, each in enumerate(order, 1):
				cursor.execute('UPDATE tasks SET priority = %s WHERE id = %s', (priority, each))
		else:
			return {'success': False, 'message': 'Give the task a title.'}
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
