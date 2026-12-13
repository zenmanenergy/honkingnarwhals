import json
import re

from werkzeug.security import generate_password_hash

from Meeting.Clock import Now
from Notify.Queue import once, queue
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID

REQUIRED = {
	'studentFirstName': 'Student First Name',
	'studentLastName': 'Student Last Name',
	'studentEmail': 'Student Email',
	'studentAge': 'Student Age',
	'studentSchool': 'Student School'
}

# Field name -> maximum length. These names match the form and the database columns.
FIELDS = {
	'studentFirstName': 100, 'studentLastName': 100, 'studentEmail': 255, 'studentPhone': 30,
	'studentAge': 2, 'studentSchool': 200,
	'parent1FirstName': 100, 'parent1LastName': 100, 'parent1Email': 255, 'parent1Phone': 30,
	'parent2FirstName': 100, 'parent2LastName': 100, 'parent2Email': 255, 'parent2Phone': 30
}

EMAIL = re.compile(r'^[^\s@]+@[^\s@]+\.[^\s@]+$')
MINIMUM_AGE = 11
MAXIMUM_AGE = 19
ADULT_AGE = 18
MINIMUM_PASSWORD = 8
MAXIMUM_PENDING = 100


def validate_student(data):
	"""Returns (cleaned values, error message or None)."""
	values = {name: str(data.get(name, '')).strip() for name in FIELDS}
	for name, label in REQUIRED.items():
		if not values[name]:
			return values, f'Please fill in the required field: {label}'
	for name, length in FIELDS.items():
		if len(values[name]) > length:
			return values, f'One of the fields is too long (limit {length} characters).'
	for name in ('studentEmail', 'parent1Email', 'parent2Email'):
		if values[name] and not EMAIL.match(values[name]):
			return values, f'Please enter a valid email address: {values[name]}'
	age = values['studentAge']
	if not (age.isascii() and age.isdigit()) or not MINIMUM_AGE <= int(age) <= MAXIMUM_AGE:
		return values, f'Student age must be between {MINIMUM_AGE} and {MAXIMUM_AGE}.'
	for number, parent in enumerate(('parent1', 'parent2'), 1):
		entered = [values[f'{parent}{name}'] for name in ('FirstName', 'LastName', 'Email', 'Phone')]
		needed = number == 1 and int(age) < ADULT_AGE
		if (needed or any(entered)) and not all(entered[:3]):
			return values, f'Please give a first name, last name and email for Parent/Guardian {number}.'
		if needed and not entered[3]:
			return values, 'Please give a phone number for Parent/Guardian 1.'
	return values, None


def find_or_add_person(cursor, role, first, last, email, phone, age=None, school=''):
	"""Same name and email means the same person. Existing details are never overwritten by the public form."""
	email = email.lower()
	cursor.execute('SELECT id FROM users WHERE email = %s AND LOWER(firstName) = LOWER(%s) AND LOWER(lastName) = LOWER(%s) LIMIT 1', (email, first, last))
	person = cursor.fetchone()
	column = 'isStudent' if role == 'student' else 'isParent'
	if person:
		cursor.execute(f'UPDATE users SET {column} = 1 WHERE id = %s', (person['id'],))
		return person['id']
	user_id = NewUUID('USR')
	cursor.execute(
		f'INSERT INTO users (id, firstName, lastName, email, phone, age, school, {column}) VALUES (%s, %s, %s, %s, %s, %s, %s, 1)',
		(user_id, first, last, email, phone, age, school)
	)
	return user_id


def save_student(data):
	"""Holds a sign-up until an admin approves it, then tells the admins."""
	values, error = validate_student(data)
	password = str(data.get('password', ''))
	if error:
		return {'success': False, 'message': error}
	if not MINIMUM_PASSWORD <= len(password) <= 200:
		return {'success': False, 'message': f'The password needs at least {MINIMUM_PASSWORD} characters.'}
	values['studentEmail'] = values['studentEmail'].lower()
	who = (values['studentFirstName'], values['studentLastName'], values['studentEmail'])

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT id FROM signups WHERE LOWER(studentFirstName) = LOWER(%s) AND LOWER(studentLastName) = LOWER(%s) AND studentEmail = %s', who)
		if cursor.fetchone():
			return {'success': False, 'message': 'That sign-up is already waiting for a mentor to approve it.'}
		cursor.execute('SELECT COUNT(*) AS total FROM signups')
		waiting = cursor.fetchone()['total']
		if waiting >= MAXIMUM_PENDING:
			return {'success': False, 'message': 'Sign-ups are closed for the moment. Please contact us.'}
		cursor.execute('INSERT INTO signups (id, studentFirstName, studentLastName, studentEmail, details, passwordHash) VALUES (%s, %s, %s, %s, %s, %s)',
			(NewUUID('SGN'), *who, json.dumps(values), generate_password_hash(password)))
		# One notice each, unless they pile up, and then one an hour so a burst of forms cannot flood anyone.
		if waiting < 5 or once(cursor, f'signup:{Now():%Y-%m-%d %H}'):
			cursor.execute('SELECT id FROM users WHERE isAdmin = 1')
			queue(cursor, [row['id'] for row in cursor.fetchall()], 'a new sign-up is waiting for approval', '/approvals', kind='direct')
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
