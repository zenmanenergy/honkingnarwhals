import json
import logging

from Notify.Concern import email_concern, flag_concern
from Notify.Queue import mentor_ids, once, parent_ids, queue
from Notify.SendQueued import send_queued
from _Lib.Claude import SummarizeClaude
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID

logger = logging.getLogger('honkingnarwhals')


def add_log_message(cursor, log_id, role, body, user_id=None):
	cursor.execute('SELECT COALESCE(MAX(seq), 0) + 1 AS n FROM logMessages WHERE logId = %s', (log_id,))
	seq = cursor.fetchone()['n']
	cursor.execute('INSERT INTO logMessages (id, logId, seq, userId, role, body) VALUES (%s, %s, %s, %s, %s, %s)',
		(NewUUID('LMS'), log_id, seq, user_id, role, body[:8000]))


def read_log(cursor, log_id):
	"""The conversation as Claude sees it: students are numbered, not named."""
	cursor.execute('SELECT userId, role, body FROM logMessages WHERE logId = %s ORDER BY seq', (log_id,))
	numbers = {}
	messages = []
	for row in cursor.fetchall():
		if row['role'] == 'claude':
			messages.append({'role': 'assistant', 'content': row['body']})
		else:
			number = numbers.setdefault(row['userId'], len(numbers) + 1)
			messages.append({'role': 'user', 'content': f"Student {number}: {row['body']}"})

	cursor.execute('SELECT COUNT(*) AS n FROM logPeople WHERE logId = %s', (log_id,))
	context = f"Students in this session log: {cursor.fetchone()['n']}"
	cursor.execute('SELECT DISTINCT tasks.title, tasks.status FROM logPeople JOIN taskPeople ON taskPeople.userId = logPeople.userId '
		'JOIN tasks ON tasks.id = taskPeople.taskId WHERE logPeople.logId = %s ORDER BY tasks.priority LIMIT 20', (log_id,))
	tasks = '\n'.join(f"- {row['title']} [{row['status']}]" for row in cursor.fetchall())
	context += f"\nTasks these students have had:\n{tasks or 'None.'}"
	cursor.execute('SELECT summary FROM logs WHERE id = %s', (log_id,))
	summary = cursor.fetchone()['summary']
	if summary:
		context += f'\n\nThe summary saved so far:\n{summary}'
	return context, messages


def run_log(log_id):
	"""Runs in a background thread."""
	try:
		cursor, connection = ConnectToDatabase()
		try:
			context, messages = read_log(cursor, log_id)
		finally:
			connection.close()

		tool, result = SummarizeClaude(context, messages)

		cursor, connection = ConnectToDatabase()
		try:
			if tool == 'submit_summary':
				steps = [str(step)[:200] for step in result.get('nextSteps', [])][:4]
				add_log_message(cursor, log_id, 'claude', 'I saved the summary below. Tell me if anything is wrong or missing.')
				cursor.execute("UPDATE logs SET status = 'ready', summary = %s, nextSteps = %s, choices = NULL, updatedAt = UTC_TIMESTAMP() WHERE id = %s",
					(result['summary'][:8000], json.dumps(steps), log_id))
			else:
				question = result['question'] if tool == 'ask_student' else result
				choices = result.get('choices', [])[:4] if tool == 'ask_student' else []
				if not question:
					raise RuntimeError('Claude returned nothing')
				add_log_message(cursor, log_id, 'claude', question)
				cursor.execute("UPDATE logs SET status = 'asking', choices = %s, updatedAt = UTC_TIMESTAMP() WHERE id = %s",
					(json.dumps(choices), log_id))
			path = f'/log?log={log_id}'
			cursor.execute('SELECT concern, summary FROM logs WHERE id = %s', (log_id,))
			log = cursor.fetchone()
			concern, emails = log['concern'], []
			if tool and result.get('concern') and not concern:
				concern = 1
				cursor.execute('UPDATE logs SET concern = 1 WHERE id = %s', (log_id,))
				emails = flag_concern(cursor, 'A session log', path)
			if tool == 'submit_summary' and not concern and once(cursor, f'summary:{log_id}'):
				cursor.execute('SELECT userId FROM logPeople WHERE logId = %s', (log_id,))
				parents = {parent for row in cursor.fetchall() for parent in parent_ids(cursor, row['userId'])}
				queue(cursor, parents, "your student's team wrote up what they worked on", path, kind='team')
				queue(cursor, mentor_ids(cursor), 'a session log is ready', path, kind='lead')
			connection.commit()
		finally:
			connection.close()
		send_queued()
		email_concern(emails, 'A session log', f'/log?log={log_id}')
	except Exception:
		logger.exception('Claude session log failed')
		cursor, connection = ConnectToDatabase()
		try:
			cursor.execute("UPDATE logs SET status = 'error', updatedAt = UTC_TIMESTAMP() WHERE id = %s", (log_id,))
			connection.commit()
		finally:
			connection.close()
