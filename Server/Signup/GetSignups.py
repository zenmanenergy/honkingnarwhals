import json

from Signup.Approver import not_approver
from _Lib.Database import ConnectToDatabase


def account_for(cursor, first, last, email):
	"""The account approval would attach to, if there already is one."""
	cursor.execute('SELECT id FROM users WHERE email = %s AND LOWER(firstName) = LOWER(%s) AND LOWER(lastName) = LOWER(%s) LIMIT 1', (email.lower(), first, last))
	return cursor.fetchone()


def get_signups(authorization):
	"""Admin only. Waiting sign-ups, and approved people who have not chosen a password yet."""
	refused = not_approver(authorization)
	if refused:
		return refused

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT id, details, createdAt FROM signups ORDER BY createdAt, id')
		signups = []
		for row in cursor.fetchall():
			values = json.loads(row['details'])
			people = []
			for prefix, role in (('student', 'Student'), ('parent1', 'Parent'), ('parent2', 'Parent')):
				first, last = values[f'{prefix}FirstName'], values[f'{prefix}LastName']
				if not first:
					continue
				email = values[f'{prefix}Email']
				people.append({'role': role, 'name': f'{first} {last}', 'email': email, 'phone': values[f'{prefix}Phone'],
					'existing': bool(account_for(cursor, first, last, email))})
			signups.append({'id': row['id'], 'age': values['studentAge'], 'school': values['studentSchool'], 'createdAt': str(row['createdAt']), 'people': people})
		cursor.execute("SELECT id, firstName, lastName, email, phone FROM users WHERE canSignIn = 1 AND passwordHash IS NULL AND email <> '' AND isAdmin = 0 ORDER BY lastName, firstName")
		return {'success': True, 'signups': signups, 'noPassword': cursor.fetchall() or []}
	finally:
		connection.close()
