"""Creates an admin, or resets the password if the email already exists.
Usage: venv/bin/python CreateAdmin.py you@example.com
"""
import getpass
import sys

from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID

MINIMUM_LENGTH = 8


def main():
	if len(sys.argv) != 2:
		sys.exit('Usage: python CreateAdmin.py you@example.com')
	load_dotenv()
	email = sys.argv[1].strip().lower()
	password = getpass.getpass(f'Password (at least {MINIMUM_LENGTH} characters): ')
	if len(password) < MINIMUM_LENGTH:
		sys.exit('Password is too short.')
	if password != getpass.getpass('Type it again: '):
		sys.exit('The passwords do not match.')

	cursor, connection = ConnectToDatabase()
	try:
		password_hash = generate_password_hash(password)
		cursor.execute('SELECT id FROM users WHERE email = %s ORDER BY isAdmin DESC, isStudent, createdAt LIMIT 1', (email,))
		user = cursor.fetchone()
		if user:
			cursor.execute('UPDATE users SET isAdmin = 1, passwordHash = %s, mustChangePassword = 0 WHERE id = %s', (password_hash, user['id']))
			cursor.execute('DELETE FROM sessions WHERE userId = %s', (user['id'],))
		else:
			first = input('First name: ').strip()
			last = input('Last name: ').strip()
			cursor.execute(
				'INSERT INTO users (id, firstName, lastName, email, isAdmin, passwordHash) VALUES (%s, %s, %s, %s, 1, %s)',
				(NewUUID('USR'), first, last, email, password_hash)
			)
		connection.commit()
		print(f'Admin ready: {email}')
	finally:
		connection.close()


if __name__ == '__main__':
	main()
