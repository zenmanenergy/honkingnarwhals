import json
import logging

from Notify.Concern import email_concern, flag_concern
from Notify.Queue import mentor_ids, queue
from Notify.SendQueued import send_queued
from _Lib.Claude import AskClaude
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID

logger = logging.getLogger('honkingnarwhals')


def add_message(cursor, idea_id, role, body):
	cursor.execute('SELECT COALESCE(MAX(seq), 0) + 1 AS n FROM ideaMessages WHERE ideaId = %s', (idea_id,))
	seq = cursor.fetchone()['n']
	cursor.execute('INSERT INTO ideaMessages (id, ideaId, seq, role, body) VALUES (%s, %s, %s, %s, %s)',
		(NewUUID('MSG'), idea_id, seq, role, body[:8000]))


def read_context(cursor, idea_id):
	"""What Claude is told. No student names or contact details."""
	cursor.execute('SELECT name, value FROM settings')
	settings = {row['name']: row['value'] for row in cursor.fetchall()}
	cursor.execute("SELECT title FROM tasks WHERE status <> 'done' ORDER BY priority LIMIT 100")
	titles = '\n'.join(f"- {row['title']}" for row in cursor.fetchall())
	cursor.execute('SELECT plan FROM ideas WHERE id = %s', (idea_id,))
	plan = cursor.fetchone()['plan']
	context = (f"Robot and shop:\n{settings.get('robot', 'Not described yet.')}\n\n"
		f"Season priorities:\n{settings.get('priorities', 'Not set yet.')}\n\n"
		f"Tasks already on the list:\n{titles or 'None.'}")
	if plan:
		context += f'\n\nYour current draft plan, which the student may ask you to change:\n{plan}'
	return context


def run_claude(idea_id):
	"""Runs in a background thread: research can take longer than a web request should."""
	try:
		cursor, connection = ConnectToDatabase()
		try:
			context = read_context(cursor, idea_id)
			cursor.execute('SELECT role, body FROM ideaMessages WHERE ideaId = %s ORDER BY seq', (idea_id,))
			messages = [{'role': 'user' if row['role'] == 'student' else 'assistant', 'content': row['body']} for row in cursor.fetchall()]
		finally:
			connection.close()

		tool, result, urls = AskClaude(context, messages)

		cursor, connection = ConnectToDatabase()
		try:
			if tool == 'submit_plan':
				sources = [url for url in result.get('sourceUrls', []) if url in urls]
				add_message(cursor, idea_id, 'claude', 'I wrote up the action plan below. Tell me anything to change.')
				cursor.execute("UPDATE ideas SET status = 'ready', plan = %s, draft = %s, sources = %s, choices = NULL, updatedAt = UTC_TIMESTAMP() WHERE id = %s",
					(result['plan'], json.dumps(result['tasks']), json.dumps(sources), idea_id))
			else:
				question = result['question'] if tool == 'ask_student' else result
				choices = result.get('choices', [])[:4] if tool == 'ask_student' else []
				if not question:
					raise RuntimeError('Claude returned nothing')
				add_message(cursor, idea_id, 'claude', question)
				cursor.execute("UPDATE ideas SET status = 'asking', choices = %s, updatedAt = UTC_TIMESTAMP() WHERE id = %s",
					(json.dumps(choices), idea_id))
			cursor.execute('SELECT userId, title, concern FROM ideas WHERE id = %s', (idea_id,))
			idea = cursor.fetchone()
			emails = []
			if tool and result.get('concern') and not idea['concern']:
				cursor.execute('UPDATE ideas SET concern = 1 WHERE id = %s', (idea_id,))
				emails = flag_concern(cursor, 'An idea chat', f'/ideas?idea={idea_id}')
			link = f'/ideas?idea={idea_id}'
			if tool == 'submit_plan':
				queue(cursor, [idea['userId']], f"the plan for '{idea['title']}' is written", link)
				queue(cursor, mentor_ids(cursor), f"a plan is waiting for approval: {idea['title']}", link, skip=idea['userId'])
			else:
				queue(cursor, [idea['userId']], f"Claude has a question about '{idea['title']}'", link)
			connection.commit()
		finally:
			connection.close()
		send_queued()
		email_concern(emails, 'An idea chat', f'/ideas?idea={idea_id}')
	except Exception:
		logger.exception('Claude request failed')
		cursor, connection = ConnectToDatabase()
		try:
			cursor.execute("UPDATE ideas SET status = 'error', updatedAt = UTC_TIMESTAMP() WHERE id = %s", (idea_id,))
			connection.commit()
		finally:
			connection.close()
