from Chat.Channels import is_lead
from Member.GetMember import get_member
from Notify.Queue import ACTIVE, has_app
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def get_status(authorization):
	"""For mentors: who has the app, and which students have a parent who does."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not is_lead(member):
		return {'success': False, 'message': 'Only mentors can see that.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute(
			'SELECT users.id, users.firstName, users.lastName, users.isStudent, users.isParent, users.isMentor, users.isAdmin, users.isScreened, '
			f'CASE WHEN {ACTIVE} THEN 1 ELSE 0 END AS approved, appStatus.openedAt, appStatus.installed, appStatus.askedAt, appStatus.confirmedAt '
			'FROM users LEFT JOIN appStatus ON appStatus.userId = users.id ORDER BY users.firstName, users.lastName')
		rows = cursor.fetchall()
		ready = {row['id']: has_app(cursor, row['id']) for row in rows}
		people = []
		for row in rows:
			if not (row['isStudent'] or row['isParent'] or row['isMentor'] or row['isAdmin']):
				continue
			if not row['approved']:
				state = 'blocked'
			elif ready[row['id']]:
				state = 'app' if row['installed'] else 'browser'
			else:
				state = 'quiet' if row['openedAt'] else 'none'
			parent = ''
			if row['isStudent']:
				cursor.execute('SELECT parentId FROM families WHERE studentId = %s', (row['id'],))
				parents = [one['parentId'] for one in cursor.fetchall()]
				parent = 'yes' if any(ready.get(one) for one in parents) else 'no app' if parents else 'not linked'
			people.append({
				'id': row['id'], 'name': f"{row['firstName']} {row['lastName'] or ''}".strip(), 'state': state, 'parent': parent,
				'role': 'mentor' if row['isMentor'] or row['isAdmin'] else 'student' if row['isStudent'] else 'parent',
				'screened': bool(row['isScreened']),
				'openedAt': f"{row['openedAt']}" if row['openedAt'] else '',
				'askedAt': f"{row['askedAt']}" if row['askedAt'] else '',
				'confirmedAt': f"{row['confirmedAt']}" if row['confirmedAt'] else ''})
		return {'success': True, 'people': people}
	finally:
		connection.close()
