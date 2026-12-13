import json

from Signup.Approver import not_approver
from Student.SaveStudent import find_or_add_person
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID


def approve_signup(authorization, signup_id):
	"""Admin only. Creates the accounts, links the family and lets them sign in.
	A password that already exists is never replaced."""
	refused = not_approver(authorization)
	if refused:
		return refused

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT details, passwordHash FROM signups WHERE id = %s', (signup_id,))
		signup = cursor.fetchone()
		if not signup:
			return {'success': False, 'message': 'That sign-up was already dealt with.'}
		values = json.loads(signup['details'])

		student_id = find_or_add_person(cursor, 'student', values['studentFirstName'], values['studentLastName'],
			values['studentEmail'], values['studentPhone'], int(values['studentAge']), values['studentSchool'])
		cursor.execute('UPDATE users SET canSignIn = 1 WHERE id = %s', (student_id,))
		cursor.execute('UPDATE users SET passwordHash = %s, mustChangePassword = 0 WHERE id = %s AND passwordHash IS NULL', (signup['passwordHash'], student_id))
		for parent in ('parent1', 'parent2'):
			first, last = values[f'{parent}FirstName'], values[f'{parent}LastName']
			if not first:
				continue
			parent_id = find_or_add_person(cursor, 'parent', first, last, values[f'{parent}Email'], values[f'{parent}Phone'])
			if parent_id == student_id:
				continue
			cursor.execute('UPDATE users SET canSignIn = 1 WHERE id = %s', (parent_id,))
			cursor.execute('SELECT id FROM families WHERE parentId = %s AND studentId = %s', (parent_id, student_id))
			if not cursor.fetchone():
				cursor.execute('INSERT INTO families (id, parentId, studentId) VALUES (%s, %s, %s)', (NewUUID('FAM'), parent_id, student_id))
		cursor.execute('DELETE FROM signups WHERE id = %s', (signup_id,))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()


def reject_signup(authorization, signup_id):
	"""Admin only. Throws the sign-up away. No account was made."""
	refused = not_approver(authorization)
	if refused:
		return refused

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM signups WHERE id = %s', (signup_id,))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
