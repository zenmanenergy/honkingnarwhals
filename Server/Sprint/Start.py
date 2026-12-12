from datetime import timedelta

from Meeting.Clock import Now
from Member.GetMember import get_member
from Notify.Queue import queue
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID


def start(authorization, goal, task_ids, days):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isMentor'] or member['isAdmin']):
		return {'success': False, 'message': 'Only mentors can start a sprint.'}
	goal = goal.strip()
	length = int(days) if days.isdigit() and 3 <= int(days) <= 42 else 14
	ids = [one for one in dict.fromkeys(task_ids.split(',')) if one]
	if not goal or len(goal) > 300 or not ids:
		return {'success': False, 'message': 'A sprint needs a goal (up to 300 characters) and at least one task.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute("SELECT 1 AS ok FROM sprints WHERE status = 'active'")
		if cursor.fetchone():
			return {'success': False, 'message': 'Finish the current sprint first.'}
		today = Now().date()
		sprint_id = NewUUID('SPR')
		cursor.execute('INSERT INTO sprints (id, goal, startsOn, endsOn) VALUES (%s, %s, %s, %s)',
			(sprint_id, goal, str(today), str(today + timedelta(days=length - 1))))
		for task_id in ids[:60]:
			cursor.execute("SELECT 1 AS ok FROM tasks WHERE id = %s AND status <> 'done'", (task_id,))
			if cursor.fetchone():
				cursor.execute('INSERT IGNORE INTO sprintTasks (id, sprintId, taskId) VALUES (%s, %s, %s)', (NewUUID('SPT'), sprint_id, task_id))
		cursor.execute('SELECT id FROM users WHERE isStudent = 1 OR isMentor = 1')
		queue(cursor, [row['id'] for row in cursor.fetchall()], f'new sprint goal: {goal}', '/sprint', skip=member['id'], kind='team')
		connection.commit()
		return {'success': True}
	finally:
		connection.close()


def set_task(authorization, task_id, on):
	"""Adds a task to the active sprint, or takes it out."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isMentor'] or member['isAdmin']):
		return {'success': False, 'message': 'Only mentors can change the sprint.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute("SELECT id FROM sprints WHERE status = 'active'")
		sprint = cursor.fetchone()
		cursor.execute('SELECT 1 AS ok FROM tasks WHERE id = %s', (task_id,))
		if not sprint or not cursor.fetchone():
			return {'success': False, 'message': 'That task or sprint is not available.'}
		if on == '1':
			cursor.execute('INSERT IGNORE INTO sprintTasks (id, sprintId, taskId) VALUES (%s, %s, %s)', (NewUUID('SPT'), sprint['id'], task_id))
		else:
			cursor.execute('DELETE FROM sprintTasks WHERE sprintId = %s AND taskId = %s', (sprint['id'], task_id))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
