import secrets
import threading

from Admin.GetSession import hash_token
from Student.SaveStudent import EMAIL
from _Lib.Database import ConnectToDatabase
from _Lib.Mail import SendMail
from _Lib.UUID import NewUUID

CODE_MINUTES = 15
# The reply is the same whether or not the address is known.
REPLY = {'success': True, 'message': 'If that address is approved, a code is on its way.'}


def send_link(email):
	"""Emails one code per approved person at this address (a parent and child may share one)."""
	email = email.strip().lower()
	if not EMAIL.match(email) or len(email) > 255:
		return {'success': False, 'message': 'Please enter a valid email address.'}

	lines = []
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM loginCodes WHERE expiresAt <= UTC_TIMESTAMP()')
		cursor.execute('SELECT id, firstName FROM users WHERE email = %s AND canSignIn = 1', (email,))
		for person in cursor.fetchall():
			# At most 3 live codes per person, which also limits how many guesses anyone gets.
			cursor.execute('SELECT COUNT(*) AS total FROM loginCodes WHERE userId = %s', (person['id'],))
			if cursor.fetchone()['total'] >= 3:
				continue
			code = f'{secrets.randbelow(1000000):06d}'
			cursor.execute(
				'INSERT INTO loginCodes (id, userId, codeHash, expiresAt) VALUES (%s, %s, %s, UTC_TIMESTAMP() + INTERVAL %s MINUTE)',
				(NewUUID('LNK'), person['id'], hash_token(person['id'] + code), CODE_MINUTES))
			lines.append(f"Code for {person['firstName']}: {code}")
		connection.commit()
	finally:
		connection.close()

	if lines:
		body = '\n'.join(lines) + f'\n\nType it into the Honking Narwhals app. It works once and expires in {CODE_MINUTES} minutes.'
		threading.Thread(target=SendMail, args=(email, 'Honking Narwhals sign-in code', body)).start()
	return REPLY
