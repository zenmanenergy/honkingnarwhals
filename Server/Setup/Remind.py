import os
import threading

from Chat.Channels import is_lead
from Member.GetMember import get_member
from Notify.Queue import ACTIVE, has_app, once
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.Mail import SendMail


def remind(authorization):
	"""Emails the setup link to everyone approved who does not have the app, at most once a day each."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not is_lead(member):
		return {'success': False, 'message': 'Only mentors can do that.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute(f'SELECT users.id, users.email FROM users WHERE {ACTIVE}')
		emails = set()
		for row in cursor.fetchall():
			cursor.execute('SELECT UTC_DATE() AS today')
			today = cursor.fetchone()['today']
			if row['email'] and not has_app(cursor, row['id']) and once(cursor, f"setup:{row['id']}:{today}"):
				emails.add(row['email'])
		connection.commit()
	finally:
		connection.close()

	site = os.getenv('SITE_URL', 'https://honkingnarwhals.com')
	body = ('Please add the Honking Narwhals app to your phone and turn notifications on.\n\n'
		f'Steps: {site}/install\n\nParents: your student cannot use private messages until you do.')

	def send():
		for email in sorted(emails):
			SendMail(email, 'Please set up the Narwhals app', body)

	if emails:
		threading.Thread(target=send).start()
	return {'success': True, 'message': f'Emailed {len(emails)}.' if emails else 'Nobody to email. Anyone without the app was already emailed today.'}
