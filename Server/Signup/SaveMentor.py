import json

from werkzeug.security import generate_password_hash

from Meeting.Clock import Now
from Notify.Queue import once, queue
from Student.SaveStudent import EMAIL, MAXIMUM_PENDING, MINIMUM_PASSWORD
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID

# Field -> longest allowed.
FIELDS = {'firstName': 100, 'lastName': 100, 'email': 255, 'phone': 30}


def failed(message):
	return {'success': False, 'message': message}


def save_mentor(data):
	"""Holds a mentor's sign-up until an admin approves it. A mentor sees student information, so nothing exists before then."""
	values = {name: str(data.get(name, '')).strip() for name in FIELDS}
	values['email'] = values['email'].lower()
	password = str(data.get('password', ''))
	if not all(values.values()):
		return failed('Please fill in every field.')
	if any(len(values[name]) > length for name, length in FIELDS.items()):
		return failed('One of the fields is too long.')
	if not EMAIL.match(values['email']):
		return failed('Please enter a valid email address.')
	if not MINIMUM_PASSWORD <= len(password) <= 200:
		return failed(f'The password needs at least {MINIMUM_PASSWORD} characters.')
	who = (values['firstName'], values['lastName'], values['email'])

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT id FROM signups WHERE LOWER(studentFirstName) = LOWER(%s) AND LOWER(studentLastName) = LOWER(%s) AND studentEmail = %s', who)
		if cursor.fetchone():
			return failed('That sign-up is already waiting for approval.')
		cursor.execute('SELECT COUNT(*) AS total FROM signups')
		waiting = cursor.fetchone()['total']
		if waiting >= MAXIMUM_PENDING:
			return failed('Sign-ups are closed for the moment. Please contact us.')
		# The student columns hold the name and email of whoever signed up.
		cursor.execute('INSERT INTO signups (id, studentFirstName, studentLastName, studentEmail, details, passwordHash) VALUES (%s, %s, %s, %s, %s, %s)',
			(NewUUID('SGN'), *who, json.dumps({'kind': 'mentor', **values}), generate_password_hash(password)))
		if waiting < 5 or once(cursor, f'signup:{Now():%Y-%m-%d %H}'):
			cursor.execute('SELECT id FROM users WHERE isAdmin = 1')
			queue(cursor, [row['id'] for row in cursor.fetchall()], 'a new mentor sign-up is waiting for approval', '/approvals', kind='direct')
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
