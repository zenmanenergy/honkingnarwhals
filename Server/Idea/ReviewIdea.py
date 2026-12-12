import json

from Member.GetMember import get_member
from Notify.Queue import queue
from Task.SaveTask import add_task, add_wait, next_priority
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def review_idea(authorization, idea_id, decision, skip=''):
	"""Mentor approval. skip is a comma-separated list of draft task numbers (starting at 1) to leave out."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isMentor'] or member['isAdmin']):
		return {'success': False, 'message': 'Only a mentor or admin can approve.'}

	cursor, connection = ConnectToDatabase()
	try:
		status = 'approved' if decision == 'approve' else 'rejected'
		# Changing the status first means two taps cannot add the tasks twice.
		cursor.execute("UPDATE ideas SET status = %s WHERE id = %s AND status = 'ready'", (status, idea_id))
		if cursor.rowcount != 1:
			return {'success': False, 'message': 'That plan is not waiting for approval.'}
		if status == 'approved':
			cursor.execute('SELECT draft FROM ideas WHERE id = %s', (idea_id,))
			draft = json.loads(cursor.fetchone()['draft'])
			skipped = {int(n) for n in skip.split(',') if n.isdigit()}
			priority = next_priority(cursor)
			created = {}
			for number, task in enumerate(draft, 1):
				if number in skipped:
					continue
				created[number] = add_task(cursor, task, priority + number, idea_id)
				for earlier in set(task.get('waitsOn') or []):
					if earlier in created and earlier != number:
						add_wait(cursor, created[number], created[earlier])
		cursor.execute('SELECT userId, title FROM ideas WHERE id = %s', (idea_id,))
		idea = cursor.fetchone()
		queue(cursor, [idea['userId']], f"your idea '{idea['title']}' was {'approved' if status == 'approved' else 'not approved'}", f'/ideas?idea={idea_id}', skip=member['id'])
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
