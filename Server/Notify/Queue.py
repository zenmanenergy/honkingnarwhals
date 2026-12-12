import threading

from _Lib.UUID import NewUUID

# Set when something is waiting, so the app knows to send after the request has committed.
waiting = threading.Event()

# Kinds a person may turn off. 'direct' (sent by a mentor) and 'safety' always arrive.
MUTABLE = ('tasks', 'schedule', 'team', 'lead', 'c-team', 'c-adults', 'c-all', 'c-direct')

# Who may be notified: approved people, and admins (who sign in with a password).
ACTIVE = '(users.canSignIn = 1 OR users.isAdmin = 1)'


def has_app(cursor, user_id):
	"""True if this person has turned notifications on somewhere."""
	cursor.execute(f'SELECT 1 AS ok FROM pushSubscriptions JOIN users ON users.id = pushSubscriptions.userId WHERE users.id = %s AND {ACTIVE} LIMIT 1', (user_id,))
	return bool(cursor.fetchone())


def queue(cursor, user_ids, text, path, skip=None, kind='tasks', urgent=False, email=True, named=True):
	"""Queues a short notification. Returns the ids of those who can be reached, including any who turned that kind off.
	Someone without the app is reached by email, for urgent messages only. Call inside the transaction that made the change."""
	reached = set()
	added = False
	for user_id in set(user_ids) - {skip}:
		cursor.execute(f"SELECT users.firstName, users.email FROM users WHERE users.id = %s AND {ACTIVE}", (user_id,))
		user = cursor.fetchone()
		if not user:
			continue
		# Safety concerns are always emailed to mentors separately, so no second email from here.
		if not has_app(cursor, user_id) and not (urgent and email and user['email'] and kind != 'safety'):
			continue
		reached.add(user_id)
		cursor.execute('SELECT 1 AS ok FROM notifyMutes WHERE userId = %s AND kind = %s', (user_id, kind))
		if kind in MUTABLE and cursor.fetchone():
			continue
		cursor.execute('INSERT INTO notices (id, userId, body, path, kind, urgent) VALUES (%s, %s, %s, %s, %s, %s)',
			(NewUUID('NTC'), user_id, (f"{user['firstName']}: {text}" if named else text)[:600], path[:200], kind, 1 if urgent else 0))
		added = True
	if added:
		waiting.set()
	return reached


def mentor_ids(cursor):
	cursor.execute('SELECT id FROM users WHERE isMentor = 1 OR isAdmin = 1')
	return [row['id'] for row in cursor.fetchall()]


def parent_ids(cursor, student_id=None):
	if student_id:
		cursor.execute('SELECT parentId AS id FROM families WHERE studentId = %s', (student_id,))
	else:
		cursor.execute('SELECT id FROM users WHERE isParent = 1')
	return [row['id'] for row in cursor.fetchall()]


def once(cursor, name):
	"""True the first time a name is seen."""
	cursor.execute('INSERT IGNORE INTO reminders (name) VALUES (%s)', (name[:150],))
	return cursor.rowcount == 1
