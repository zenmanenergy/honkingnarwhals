from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.Skills import SKILLS


def get_tasks(authorization):
	"""Every task with who is on it and what it waits on. First names only."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute("SELECT * FROM tasks ORDER BY CASE WHEN status = 'done' THEN 1 ELSE 0 END, priority LIMIT 500")
		tasks = cursor.fetchall()
		by_id = {}
		for task in tasks:
			task['dueDate'] = str(task['dueDate']) if task['dueDate'] else ''
			task['hours'] = float(task['hours']) if task['hours'] is not None else None
			task['people'] = []
			task['waitingOn'] = []
			by_id[task['id']] = task
		cursor.execute('SELECT taskPeople.taskId, users.id, users.firstName FROM taskPeople JOIN users ON users.id = taskPeople.userId')
		for row in cursor.fetchall():
			if row['taskId'] in by_id:
				by_id[row['taskId']]['people'].append({'id': row['id'], 'firstName': row['firstName']})
		cursor.execute("SELECT taskWaits.taskId, tasks.title FROM taskWaits JOIN tasks ON tasks.id = taskWaits.waitsOnId WHERE tasks.status <> 'done'")
		for row in cursor.fetchall():
			if row['taskId'] in by_id:
				by_id[row['taskId']]['waitingOn'].append(row['title'])

		result = {'success': True, 'tasks': tasks, 'skills': SKILLS, 'students': [], 'settings': {}}
		if member['isMentor'] or member['isAdmin']:
			cursor.execute('SELECT id, firstName FROM users WHERE isStudent = 1 ORDER BY firstName')
			result['students'] = cursor.fetchall()
			cursor.execute('SELECT name, value FROM settings')
			result['settings'] = {row['name']: row['value'] for row in cursor.fetchall()}
		return result
	finally:
		connection.close()
