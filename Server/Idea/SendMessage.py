import threading

from Idea.RunClaude import add_message, run_claude
from Member.GetMember import get_member
from _Lib.ClaudeLimit import over_limit
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID


def failed(message):
	return {'success': False, 'message': message}


def send_message(authorization, idea_id, text):
	"""An empty idea_id starts a new idea. An empty text retries after an error."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isStudent'] or member['isMentor'] or member['isAdmin']):
		return failed('Students and mentors can add ideas.')
	text = text.strip()[:2000]

	cursor, connection = ConnectToDatabase()
	try:
		status = None
		if idea_id:
			cursor.execute('SELECT userId, status, CASE WHEN updatedAt < UTC_TIMESTAMP() - INTERVAL 5 MINUTE THEN 1 ELSE 0 END AS stale FROM ideas WHERE id = %s', (idea_id,))
			idea = cursor.fetchone()
			if not idea or idea['userId'] != member['id']:
				return failed('You can only reply to your own ideas.')
			status = idea['status']
			if status == 'approved' or (status == 'thinking' and not idea['stale']):
				return failed('This idea cannot take a reply right now.')
		if not text and status not in ('error', 'thinking'):
			return failed('Type your idea first.')
		if over_limit(cursor, member['id']):
			return failed('The daily limit for Claude is used up. Try again tomorrow.')

		if not idea_id:
			idea_id = NewUUID('IDE')
			cursor.execute("INSERT INTO ideas (id, userId, title, status) VALUES (%s, %s, %s, 'thinking')", (idea_id, member['id'], text[:200]))
		if text:
			add_message(cursor, idea_id, 'student', text)
		cursor.execute("UPDATE ideas SET status = 'thinking', choices = NULL, updatedAt = UTC_TIMESTAMP() WHERE id = %s", (idea_id,))
		connection.commit()
	finally:
		connection.close()

	threading.Thread(target=run_claude, args=(idea_id,), daemon=True).start()
	return {'success': True, 'id': idea_id}
