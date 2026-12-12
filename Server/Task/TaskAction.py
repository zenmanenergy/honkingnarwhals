from Member.GetMember import get_member
from Notify.Queue import mentor_ids, queue
from Task.AssignTask import assign_task, join_task
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

STUCK_REASONS = ['Missing a part', 'Need a mentor', 'Not sure how', 'Something broke']


def failed(message):
	return {'success': False, 'message': message}


def task_action(authorization, action, task_id='', value=''):
	"""next, claim, swap, done, stuck, unstick, approve, reject, assign."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	return task_action_for(member, action, task_id, value)


def task_action_for(member, action, task_id='', value=''):
	"""The same, for someone already identified (used by the route above)."""
	me = member['id']
	lead = member['isMentor'] or member['isAdmin']

	cursor, connection = ConnectToDatabase()
	try:
		if action == 'next':
			task = assign_task(cursor, me, actor=me)
			connection.commit()
			return {'success': True, 'task': task['title'] if task else None}

		cursor.execute('SELECT id, title, status, skill, peopleNeeded FROM tasks WHERE id = %s', (task_id,))
		task = cursor.fetchone()
		if not task:
			return failed('That task no longer exists.')
		cursor.execute('SELECT userId FROM taskPeople WHERE taskId = %s', (task_id,))
		people = [row['userId'] for row in cursor.fetchall()]
		mine = me in people
		link = f'/tasks?task={task_id}'

		def set_status(status, reason=''):
			cursor.execute('UPDATE tasks SET status = %s, stuckReason = %s, statusAt = UTC_TIMESTAMP() WHERE id = %s', (status, reason, task_id))

		if action == 'claim':
			if not member['isStudent'] or task['status'] not in ('todo', 'doing') or len(people) >= task['peopleNeeded']:
				return failed('That task is not open.')
			cursor.execute('SELECT 1 AS ok FROM skills WHERE userId = %s AND skill = %s', (me, task['skill']))
			if task['skill'] and not cursor.fetchone():
				return failed(f"You need the {task['skill']} sign-off first.")
			join_task(cursor, task_id, me)
			queue(cursor, people, f"{member['firstName']} joined you on {task['title']}", link)
		elif action == 'swap':
			if not mine or task['status'] != 'doing':
				return failed('You can only swap a task you are working on.')
			cursor.execute('DELETE FROM taskPeople WHERE taskId = %s AND userId = %s', (task_id, me))
			if len(people) == 1:
				set_status('todo')
			assign_task(cursor, me, skip_id=task_id, actor=me)
		elif action in ('done', 'stuck'):
			if not (mine or lead) or task['status'] != 'doing':
				return failed('That task is not in progress for you.')
			if action == 'stuck':
				if value not in STUCK_REASONS:
					return failed('Pick a reason.')
				set_status('stuck', value)
				queue(cursor, mentor_ids(cursor), f"stuck on {task['title']}: {value}", link, skip=me, kind='lead')
			else:
				set_status('check')
				queue(cursor, mentor_ids(cursor), f"ready to check: {task['title']}", link, skip=me, kind='lead')
			for person in people:
				assign_task(cursor, person, skip_id=task_id, actor=me)
		elif action == 'unstick':
			if not (mine or lead) or task['status'] != 'stuck':
				return failed('That task is not stuck.')
			set_status('doing' if people else 'todo')
		elif action in ('approve', 'reject'):
			if task['status'] != 'check':
				return failed('That task is not waiting for a check.')
			if mine or not (lead or member['isStudent']):
				return failed('Another student or a mentor has to check this.')
			set_status('done' if action == 'approve' else 'doing')
			if action == 'reject':
				queue(cursor, people, f"sent back after the check: {task['title']}", link, skip=me)
			if action == 'approve':
				queue(cursor, people, f"passed the check: {task['title']}", link, skip=me)
				for person in people:
					assign_task(cursor, person, actor=me)
		elif action == 'assign':
			if not lead:
				return failed('Only a mentor or admin can assign.')
			cursor.execute('DELETE FROM taskPeople WHERE taskId = %s', (task_id,))
			if value:
				cursor.execute('SELECT id FROM users WHERE id = %s AND isStudent = 1', (value,))
				if not cursor.fetchone():
					return failed('Pick a student.')
				set_status('todo')
				join_task(cursor, task_id, value)
				queue(cursor, [value], f"your new task is {task['title']}", link, skip=me)
			else:
				set_status('todo')
		else:
			return failed('Unknown action.')
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
