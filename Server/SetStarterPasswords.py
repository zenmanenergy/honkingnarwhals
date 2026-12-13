"""Gives everyone who has not chosen a password a starter one, to be changed at first sign-in.
Usage: venv/bin/python SetStarterPasswords.py [word]      (the word is "password" if left out)

People who already chose their own password, and admins, are left alone.
Those who share an email get the word, a dash and their first name, so that each lands in their own account.
"""
import sys

from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

from _Lib.Database import ConnectToDatabase

MINIMUM_LENGTH = 8


def plan(cursor, word):
	"""Returns who gets which password, and who cannot be given one."""
	cursor.execute('SELECT id, firstName, lastName, email, isAdmin, canSignIn, passwordHash, mustChangePassword FROM users ORDER BY lastName, firstName')
	everyone = cursor.fetchall()
	sharing = {}
	for person in everyone:
		if person['email'] and (person['canSignIn'] or person['isAdmin']):
			sharing.setdefault(person['email'].lower(), []).append(person)

	changes, skipped = [], []
	for person in everyone:
		waiting = not person['passwordHash'] or person['mustChangePassword']
		if person['isAdmin'] or not waiting:
			continue
		name = f"{person['firstName']} {person['lastName']}".strip()
		if not person['canSignIn']:
			skipped.append((name, 'sign-in is turned off'))
			continue
		if not person['email']:
			skipped.append((name, 'no email address'))
			continue
		others = sharing[person['email'].lower()]
		password = word
		if len(others) > 1:
			first = person['firstName'].strip().lower()
			if not first or sum(other['firstName'].strip().lower() == first for other in others) > 1:
				skipped.append((name, 'shares an email and a first name with someone'))
				continue
			password = f'{word}-{first}'
		changes.append((person['id'], name, person['email'], password))
	return changes, skipped


def apply(cursor, changes):
	for user_id, _, _, password in changes:
		cursor.execute('UPDATE users SET passwordHash = %s, mustChangePassword = 1 WHERE id = %s', (generate_password_hash(password), user_id))
		cursor.execute('DELETE FROM sessions WHERE userId = %s', (user_id,))


def main():
	word = sys.argv[1].strip() if len(sys.argv) > 1 else 'password'
	if len(word) < MINIMUM_LENGTH:
		sys.exit(f'The word needs at least {MINIMUM_LENGTH} characters.')
	load_dotenv()
	cursor, connection = ConnectToDatabase()
	try:
		changes, skipped = plan(cursor, word)
		for name, reason in skipped:
			print(f'Skipped {name}: {reason}')
		if not changes:
			print('Nobody needs a starter password.')
			return
		for _, name, email, password in changes:
			print(f'{name}  {email}  {password}')
		if input(f'Set these {len(changes)} passwords? Type yes: ').strip().lower() != 'yes':
			print('Nothing changed.')
			return
		apply(cursor, changes)
		connection.commit()
		print('Done. Each person chooses their own password when they first sign in.')
	finally:
		connection.close()


if __name__ == '__main__':
	main()
