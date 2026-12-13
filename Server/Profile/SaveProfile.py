from werkzeug.security import check_password_hash

from Meeting.Clock import Now
from Member.GetMember import get_member
from Notify.Queue import once, queue
from Student.SaveStudent import EMAIL
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

# Field -> longest allowed.
FIELDS = {'firstName': 100, 'lastName': 100, 'email': 255, 'phone': 30, 'address': 300, 'school': 200}


def failed(message):
	return {'success': False, 'message': message}


def save_profile(authorization, data):
	"""Your own details. Roles, access and family links are not changed here.
	A new email address needs the password, because it is what you sign in with."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	values = {name: str(data.get(name, '')).strip() for name in FIELDS}
	values['email'] = values['email'].lower()
	age = str(data.get('age', '')).strip()
	if not values['firstName'] or not values['lastName'] or not values['email']:
		return failed('First name, last name and email are needed.')
	if any(len(values[name]) > length for name, length in FIELDS.items()):
		return failed('One of the fields is too long.')
	if not EMAIL.match(values['email']):
		return failed('That email address is not valid.')
	if age and not (age.isascii() and age.isdigit() and 0 < int(age) <= 120):
		return failed('Age must be a number from 1 to 120.')

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT firstName, lastName, email, passwordHash, isAdmin FROM users WHERE id = %s', (member['id'],))
		person = cursor.fetchone()
		if values['email'] != person['email'].lower():
			password = data.get('password', '')
			if not person['passwordHash'] or not check_password_hash(person['passwordHash'], password):
				return failed('Enter your current password to change your email.')
			# People who share an email are told apart by their password.
			cursor.execute('SELECT passwordHash, isAdmin FROM users WHERE email = %s AND id <> %s', (values['email'], member['id']))
			others = cursor.fetchall()
			if any(row['passwordHash'] and check_password_hash(row['passwordHash'], password) for row in others):
				return failed('That email cannot be used with your password. Change your password first.')
			if person['isAdmin'] and any(row['isAdmin'] for row in others):
				return failed('Another admin already uses that email.')
		columns = list(FIELDS) + ['age']
		cursor.execute(f"UPDATE users SET {', '.join(f'{column} = %s' for column in columns)} WHERE id = %s",
			[values[name] for name in FIELDS] + [int(age) if age else None, member['id']])

		# Names show in chat, so the admins hear about a change.
		before = f"{person['firstName']} {person['lastName']}"
		after = f"{values['firstName']} {values['lastName']}"
		if before != after and not person['isAdmin'] and once(cursor, f"name:{member['id']}:{Now():%Y-%m-%d %H}"):
			cursor.execute('SELECT id FROM users WHERE isAdmin = 1')
			queue(cursor, [row['id'] for row in cursor.fetchall()], f'{before} changed their name to {after}.', '/approvals', kind='lead', email=False, named=False)
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
