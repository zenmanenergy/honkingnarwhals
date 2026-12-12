import os

from Notify.Queue import mentor_ids, queue
from _Lib.Mail import SendMail


def flag_concern(cursor, what, path):
	"""Tells every mentor now. Returns the addresses to email once the change is saved."""
	queue(cursor, mentor_ids(cursor), f'{what} may describe a safety or wellbeing concern. Please read it now.', path, kind='safety', urgent=True)
	cursor.execute("SELECT email FROM users WHERE (isMentor = 1 OR isAdmin = 1) AND email <> ''")
	return [row['email'] for row in cursor.fetchall()]


def email_concern(emails, what, path):
	site = os.getenv('SITE_URL', 'https://honkingnarwhals.com')
	for email in set(emails):
		SendMail(email, 'Please check: possible safety concern', f'{what} may describe a safety or wellbeing concern.\n\n{site}{path}')
