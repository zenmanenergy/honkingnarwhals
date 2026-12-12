from Notify.Queue import queue
from _Lib.UUID import NewUUID

# A task is ready when nothing it waits on is unfinished.
READY = ("NOT EXISTS (SELECT 1 FROM taskWaits JOIN tasks AS earlier ON earlier.id = taskWaits.waitsOnId "
	"WHERE taskWaits.taskId = tasks.id AND earlier.status <> 'done')")


# Tasks in the active sprint are handed out before anything else.
IN_SPRINT = ("tasks.id IN (SELECT sprintTasks.taskId FROM sprintTasks JOIN sprints ON sprints.id = sprintTasks.sprintId "
	"WHERE sprints.status = 'active')")


def join_task(cursor, task_id, user_id):
	cursor.execute('INSERT IGNORE INTO taskPeople (id, taskId, userId) VALUES (%s, %s, %s)', (NewUUID('TPE'), task_id, user_id))
	cursor.execute("UPDATE tasks SET status = 'doing' WHERE id = %s AND status = 'todo'", (task_id,))


def assign_task(cursor, user_id, skip_id='', actor=None):
	"""Returns the student's current task, giving them one if they have none. None if not a student or nothing fits.
	Order: sprint tasks, then a task needing a partner, then priority, then due date, then the subsystem they know."""
	cursor.execute('SELECT id FROM users WHERE id = %s AND isStudent = 1', (user_id,))
	if not cursor.fetchone():
		return None

	cursor.execute(
		"SELECT tasks.id, tasks.title FROM taskPeople JOIN tasks ON tasks.id = taskPeople.taskId "
		"WHERE taskPeople.userId = %s AND tasks.status = 'doing' ORDER BY tasks.priority LIMIT 1", (user_id,))
	current = cursor.fetchone()
	if current:
		return current

	cursor.execute(
		"SELECT tasks.subsystem FROM taskPeople JOIN tasks ON tasks.id = taskPeople.taskId "
		"WHERE taskPeople.userId = %s ORDER BY tasks.priority DESC LIMIT 1", (user_id,))
	last = cursor.fetchone()

	people = '(SELECT COUNT(*) FROM taskPeople WHERE taskPeople.taskId = tasks.id)'
	cursor.execute(
		f"SELECT tasks.id, tasks.title FROM tasks WHERE tasks.status IN ('todo', 'doing') AND {people} < tasks.peopleNeeded "
		f"AND {READY} AND tasks.id <> %s "
		"AND (tasks.skill = '' OR tasks.skill IN (SELECT skill FROM skills WHERE userId = %s)) "
		"AND tasks.id NOT IN (SELECT taskId FROM taskPeople WHERE userId = %s) "
		f"ORDER BY CASE WHEN {IN_SPRINT} THEN 0 ELSE 1 END, CASE WHEN {people} > 0 THEN 0 ELSE 1 END, tasks.priority, "
		"CASE WHEN tasks.dueDate IS NULL THEN 1 ELSE 0 END, tasks.dueDate, "
		"CASE WHEN tasks.subsystem = %s THEN 0 ELSE 1 END, tasks.id LIMIT 1",
		(skip_id, user_id, user_id, last['subsystem'] if last else ''))
	task = cursor.fetchone()
	if task:
		join_task(cursor, task['id'], user_id)
		queue(cursor, [user_id], f"your new task is {task['title']}", f"/tasks?task={task['id']}", skip=actor)
	return task
