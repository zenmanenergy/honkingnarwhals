import re

from Meeting.Clock import Now
from Notify.Queue import mentor_ids, once, queue
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID

REQUIRED = {
	'studentFirstName': 'Student First Name',
	'studentLastName': 'Student Last Name',
	'studentEmail': 'Student Email',
	'studentAge': 'Student Age',
	'studentSchool': 'Student School',
	'parent1FirstName': 'Parent/Guardian 1 First Name',
	'parent1LastName': 'Parent/Guardian 1 Last Name',
	'parent1Email': 'Parent/Guardian 1 Email',
	'parent1Phone': 'Parent/Guardian 1 Phone'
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
	"""Validates a signup, then saves the student, the parents and the links between them."""
	values, error = validate_student(data)
	if error:
		return {'success': False, 'message': error}

	cursor, connection = ConnectToDatabase()
	try:
		student_id = find_or_add_person(cursor, 'student', values['studentFirstName'], values['studentLastName'],
			values['studentEmail'], values['studentPhone'], int(values['studentAge']), values['studentSchool'])
		for parent in ('parent1', 'parent2'):
			first, last = values[f'{parent}FirstName'], values[f'{parent}LastName']
			if not (first or last):
				continue
			parent_id = find_or_add_person(cursor, 'parent', first, last, values[f'{parent}Email'], values[f'{parent}Phone'])
			cursor.execute('SELECT id FROM families WHERE parentId = %s AND studentId = %s', (parent_id, student_id))
			if parent_id != student_id and not cursor.fetchone():
				cursor.execute('INSERT INTO families (id, parentId, studentId) VALUES (%s, %s, %s)', (NewUUID('FAM'), parent_id, student_id))
		# At most one notice an hour, so a burst of forms cannot flood anyone.
		if once(cursor, f'signup:{Now():%Y-%m-%d %H}'):
			queue(cursor, mentor_ids(cursor), 'a new sign-up is waiting for approval', '/admin', kind='lead')
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
