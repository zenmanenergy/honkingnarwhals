from datetime import date, timedelta

from Meeting.Clock import Now

# The retrospective opens this many days before the end and stays open until the next sprint starts.
RETRO_DAYS = 3


def latest(cursor):
	"""The active sprint, or else the last finished one."""
	cursor.execute("SELECT id, goal, startsOn, endsOn, status, review FROM sprints ORDER BY CASE status WHEN 'active' THEN 0 ELSE 1 END, endsOn DESC, createdAt DESC LIMIT 1")
	return cursor.fetchone()


def day(value):
	return date.fromisoformat(str(value)[:10])


def retro_open(sprint):
	return bool(sprint) and (sprint['status'] == 'done' or Now().date() >= day(sprint['endsOn']) - timedelta(days=RETRO_DAYS - 1))


def sprint_tasks(cursor, sprint_id):
	cursor.execute('SELECT tasks.id, tasks.title, tasks.status, tasks.stuckReason FROM sprintTasks JOIN tasks ON tasks.id = sprintTasks.taskId '
		'WHERE sprintTasks.sprintId = %s ORDER BY tasks.priority', (sprint_id,))
	return cursor.fetchall()


def summary(cursor, member):
	"""The short version for the Today screen."""
	sprint = latest(cursor)
	if not sprint:
		return None
	tasks = sprint_tasks(cursor, sprint['id'])
	cursor.execute('SELECT 1 AS ok FROM retroAnswers WHERE sprintId = %s AND userId = %s', (sprint['id'], member['id']))
	return {'goal': sprint['goal'], 'active': sprint['status'] == 'active', 'daysLeft': (day(sprint['endsOn']) - Now().date()).days,
		'done': sum(1 for task in tasks if task['status'] == 'done'), 'total': len(tasks),
		'askRetro': bool(member['isStudent']) and retro_open(sprint) and not cursor.fetchone()}
