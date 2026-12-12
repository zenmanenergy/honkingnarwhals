import logging

from Member.GetMember import get_member
from Sprint.Sprints import day, latest, sprint_tasks
from _Lib.Claude import ReviewSprint
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

logger = logging.getLogger('honkingnarwhals')


def finish(authorization):
	"""Ends the active sprint and writes its review. Run again to rewrite it after more students have answered."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isMentor'] or member['isAdmin']):
		return {'success': False, 'message': 'Only mentors can finish a sprint.'}
	cursor, connection = ConnectToDatabase()
	try:
		sprint = latest(cursor)
		if not sprint:
			return {'success': False, 'message': 'There is no sprint yet.'}
		tasks = sprint_tasks(cursor, sprint['id'])
		done = [t['title'] for t in tasks if t['status'] == 'done']
		left = [f"{t['title']}{' (stuck: ' + t['stuckReason'] + ')' if t['status'] == 'stuck' and t['stuckReason'] else ''}" for t in tasks if t['status'] != 'done']
		cursor.execute('SELECT summary FROM logs WHERE summary IS NOT NULL AND concern = 0 AND workDate >= %s ORDER BY workDate DESC LIMIT 12', (str(day(sprint['startsOn'])),))
		logs = [row['summary'][:800] for row in cursor.fetchall()]
		# Flagged answers stay between the student and the mentors.
		cursor.execute('SELECT helped, inWay FROM retroAnswers WHERE sprintId = %s AND concern = 0', (sprint['id'],))
		answers = cursor.fetchall()
		if sprint['status'] == 'active':
			cursor.execute("UPDATE sprints SET status = 'done' WHERE id = %s", (sprint['id'],))
			connection.commit()
	finally:
		connection.close()

	facts = f"Done ({len(done)} of {len(tasks)}): {'; '.join(done) or 'nothing'}\nNot done: {'; '.join(left) or 'nothing'}"
	data = (f"Goal: {sprint['goal']}\n{facts}\nSession summaries:\n" + '\n'.join(logs)
		+ '\nWhat helped: ' + '; '.join(a['helped'] for a in answers if a['helped'])
		+ '\nWhat got in the way: ' + '; '.join(a['inWay'] for a in answers if a['inWay']))
	try:
		review = ReviewSprint(data)
	except Exception:
		logger.exception('Sprint review failed')
		review = facts

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('UPDATE sprints SET review = %s WHERE id = %s', (review[:4000], sprint['id']))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
