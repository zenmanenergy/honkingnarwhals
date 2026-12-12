from Member.GetMember import get_member
from Sprint.Sprints import day, latest, retro_open, sprint_tasks, summary
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def get_sprint(authorization):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	lead = bool(member['isMentor'] or member['isAdmin'])
	cursor, connection = ConnectToDatabase()
	try:
		result = {'success': True, 'lead': lead, 'student': bool(member['isStudent']), 'sprint': summary(cursor, member), 'tasks': [], 'others': []}
		sprint = latest(cursor)
		if not sprint:
			return result
		result['tasks'] = sprint_tasks(cursor, sprint['id'])
		result['sprint'].update({'startsOn': str(day(sprint['startsOn'])), 'endsOn': str(day(sprint['endsOn'])),
			'review': sprint['review'] or '', 'retroOpen': retro_open(sprint)})
		cursor.execute('SELECT helped, inWay FROM retroAnswers WHERE sprintId = %s AND userId = %s', (sprint['id'], member['id']))
		result['mine'] = cursor.fetchone()
		if lead:
			if sprint['status'] == 'active':
				cursor.execute("SELECT id, title FROM tasks WHERE status <> 'done' AND id NOT IN (SELECT taskId FROM sprintTasks WHERE sprintId = %s) ORDER BY priority LIMIT 60", (sprint['id'],))
				result['others'] = cursor.fetchall()
			cursor.execute('SELECT users.firstName, retroAnswers.helped, retroAnswers.inWay FROM retroAnswers JOIN users ON users.id = retroAnswers.userId '
				'WHERE retroAnswers.sprintId = %s ORDER BY users.firstName', (sprint['id'],))
			result['answers'] = cursor.fetchall()
		return result
	finally:
		connection.close()
