import json
from datetime import datetime

from Meeting.Clock import FORMAT, Now
from Member.GetMember import get_member
from Task.SaveTask import add_task, next_priority
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID


def failed(message):
	return {'success': False, 'message': message}


def move_to_top(cursor, task_id):
	cursor.execute("SELECT id FROM tasks WHERE status <> 'done' ORDER BY priority, id")
	order = [row['id'] for row in cursor.fetchall()]
	if task_id not in order:
		return False
	order.remove(task_id)
	for priority, each in enumerate([task_id] + order, 1):
		cursor.execute('UPDATE tasks SET priority = %s WHERE id = %s', (priority, each))
	return True


def apply_change(cursor, kind, action, user_id):
	"""Returns an error message, or None when the change was made."""
	if kind == 'top':
		return None if move_to_top(cursor, action['id']) else 'That task is finished or gone.'
	if kind == 'due':
		cursor.execute('UPDATE tasks SET dueDate = %s WHERE id = %s', (action['due'], action['id']))
		return None if cursor.rowcount else 'That task is gone, or already has that date.'
	if kind == 'add_task':
		add_task(cursor, action, next_priority(cursor))
		return None
	if kind == 'meeting':
		# A suggested meeting: it still needs an adult before anyone can confirm it.
		try:
			starts = datetime.strptime(action['start'], FORMAT)
			ends = datetime.strptime(action['end'], FORMAT)
		except ValueError:
			return 'That time is not valid.'
		if starts < Now() or not starts < ends:
			return 'That time has passed or is not valid.'
		cursor.execute('INSERT INTO meetings (id, title, startsAt, endsAt, createdBy) VALUES (%s, %s, %s, %s, %s)',
			(NewUUID('MTG'), action['title'], str(starts), str(ends), user_id))
		return None
	return 'That one has to be done by hand.'


def apply_suggestion(authorization, suggestion_id, decision):
	"""decision is 'apply' or 'dismiss'."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isMentor'] or member['isAdmin']):
		return failed('Only a mentor or admin can do that.')
	cursor, connection = ConnectToDatabase()
	try:
		status = 'applied' if decision == 'apply' else 'dismissed'
		# Changing the status first means two taps cannot apply it twice.
		cursor.execute("UPDATE suggestions SET status = %s WHERE id = %s AND status = 'new'", (status, suggestion_id))
		if cursor.rowcount != 1:
			return failed('That suggestion was already handled.')
		if status == 'applied':
			cursor.execute('SELECT kind, action FROM suggestions WHERE id = %s', (suggestion_id,))
			row = cursor.fetchone()
			problem = apply_change(cursor, row['kind'], json.loads(row['action']), member['id'])
			if problem:
				connection.rollback()
				return failed(problem)
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
