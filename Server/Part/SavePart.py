from Member.GetMember import get_member
from Notify.Queue import mentor_ids, queue
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID


def failed(message):
	return {'success': False, 'message': message}


def save_part(authorization, action, part_id='', name='', quantity='1', reason='', task_id=''):
	"""Anyone can ask for a part. Mentors and admins mark it ordered, arrived or dropped."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	lead = member['isMentor'] or member['isAdmin']
	cursor, connection = ConnectToDatabase()
	try:
		if action == 'request':
			name = name.strip()[:200]
			if not name or not quantity.isdigit() or not 1 <= int(quantity) <= 1000:
				return failed('Say what part and how many.')
			cursor.execute('SELECT id FROM tasks WHERE id = %s', (task_id,))
			cursor.execute('INSERT INTO parts (id, name, quantity, reason, requestedBy, taskId) VALUES (%s, %s, %s, %s, %s, %s)',
				(NewUUID('PRT'), name, int(quantity), reason.strip()[:500], member['id'], task_id if cursor.fetchone() else None))
			queue(cursor, mentor_ids(cursor), f'part requested: {name} x{quantity}', '/parts', skip=member['id'], kind='lead')
		elif action in ('ordered', 'arrived', 'dropped'):
			if not lead:
				return failed('Only a mentor or admin can change that.')
			cursor.execute('SELECT name, requestedBy, taskId, status FROM parts WHERE id = %s', (part_id,))
			part = cursor.fetchone()
			if not part or part['status'] == action:
				return failed('That part was already updated.')
			cursor.execute('UPDATE parts SET status = %s WHERE id = %s', (action, part_id))
			people = {part['requestedBy']} - {None}
			if action == 'arrived' and part['taskId']:
				cursor.execute('SELECT userId FROM taskPeople WHERE taskId = %s', (part['taskId'],))
				workers = [row['userId'] for row in cursor.fetchall()]
				people.update(workers)
				# The wait is over, so the task is no longer stuck.
				cursor.execute("UPDATE tasks SET status = %s, stuckReason = '', statusAt = UTC_TIMESTAMP() WHERE id = %s AND status = 'stuck' AND stuckReason = 'Missing a part'",
					('doing' if workers else 'todo', part['taskId']))
			words = {'ordered': 'was ordered', 'arrived': 'has arrived', 'dropped': 'will not be ordered. Ask a mentor why'}
			queue(cursor, people, f"{part['name']} {words[action]}", '/parts', skip=member['id'])
		else:
			return failed('Unknown action.')
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
