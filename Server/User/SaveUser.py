from werkzeug.security import generate_password_hash

from Admin.GetSession import get_session, hash_token
from Student.SaveStudent import EMAIL
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.Skills import SKILLS
from _Lib.UUID import NewUUID

MINIMUM_PASSWORD = 12
TEXT_FIELDS = {'firstName': 100, 'lastName': 100, 'email': 255, 'phone': 30, 'school': 200}
ROLE_FIELDS = ['isStudent', 'isParent', 'isMentor', 'isAdmin']
FLAG_FIELDS = ['canSignIn', 'isScreened', 'usuallyFridays']


def failed(message):
	return {'success': False, 'message': message}


def save_user(authorization, data):
	"""Admin only. An empty id adds a new person, otherwise that person is updated."""
	session = get_session(authorization)
	if not session:
		return LoggedOut()

	user_id = data.get('id', '')
	values = {name: str(data.get(name, '')).strip() for name in TEXT_FIELDS}
	values['email'] = values['email'].lower()
	roles = {name: 1 if data.get(name) == '1' else 0 for name in ROLE_FIELDS}
	flags = {name: 1 if data.get(name) == '1' else 0 for name in FLAG_FIELDS}
	age = str(data.get('age', '')).strip()
	password = data.get('password', '')

	if not values['firstName'] or not values['lastName']:
		return failed('First and last name are required.')
	if any(len(values[name]) > length for name, length in TEXT_FIELDS.items()):
		return failed('One of the fields is too long.')
	if values['email'] and not EMAIL.match(values['email']):
		return failed('That email address is not valid.')
	if age and not (age.isascii() and age.isdigit() and 0 < int(age) <= 120):
		return failed('Age must be a number from 1 to 120.')
	if not any(roles.values()):
		return failed('Choose at least one role.')
	if user_id == session['userId'] and not roles['isAdmin']:
		return failed('You cannot remove your own admin role.')

	cursor, connection = ConnectToDatabase()
	try:
		existing = None
		if user_id:
			cursor.execute('SELECT passwordHash FROM users WHERE id = %s', (user_id,))
			existing = cursor.fetchone()
			if not existing:
				return failed('That user no longer exists.')

		password_hash = existing['passwordHash'] if existing else None
		if roles['isAdmin']:
			if not values['email']:
				return failed('An admin needs an email address to log in.')
			cursor.execute('SELECT id FROM users WHERE email = %s AND isAdmin = 1 AND id <> %s', (values['email'], user_id))
			if cursor.fetchone():
				return failed('Another admin already uses that email.')
			if password and len(password) < MINIMUM_PASSWORD:
				return failed(f'The password needs at least {MINIMUM_PASSWORD} characters.')
			if password:
				password_hash = generate_password_hash(password)
			if not password_hash:
				return failed('Set a password for this admin.')
		else:
			password_hash = None

		columns = list(TEXT_FIELDS) + ['age'] + ROLE_FIELDS + FLAG_FIELDS + ['passwordHash']
		row = [values[name] for name in TEXT_FIELDS] + [int(age) if age else None] + [roles[name] for name in ROLE_FIELDS] + [flags[name] for name in FLAG_FIELDS] + [password_hash]
		if user_id:
			cursor.execute(f"UPDATE users SET {', '.join(f'{column} = %s' for column in columns)} WHERE id = %s", row + [user_id])
			# Log that person out where access was taken away, keeping the session doing the editing.
			if password or not roles['isAdmin']:
				cursor.execute("DELETE FROM sessions WHERE userId = %s AND kind = 'admin' AND tokenHash <> %s", (user_id, hash_token(authorization)))
			if not flags['canSignIn']:
				cursor.execute("DELETE FROM sessions WHERE userId = %s AND kind = 'member'", (user_id,))
				cursor.execute('DELETE FROM loginCodes WHERE userId = %s', (user_id,))
		else:
			user_id = NewUUID('USR')
			cursor.execute(f"INSERT INTO users (id, {', '.join(columns)}) VALUES ({', '.join(['%s'] * (len(columns) + 1))})", [user_id] + row)
		cursor.execute('DELETE FROM skills WHERE userId = %s', (user_id,))
		for skill in set(data.get('skills', '').split(',')) & set(SKILLS):
			cursor.execute('INSERT INTO skills (id, userId, skill) VALUES (%s, %s, %s)', (NewUUID('SKL'), user_id, skill))
		connection.commit()
		return {'success': True, 'id': user_id}
	finally:
		connection.close()
