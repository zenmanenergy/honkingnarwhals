import logging
import os

from Meeting.Clock import Now
from Notify.Queue import ACTIVE
from _Lib.Database import ConnectToDatabase
from _Lib.Mail import SendMail
from _Lib.Push import SendPush

logger = logging.getLogger('honkingnarwhals')
# Outside these hours only urgent messages go out; the rest wait for morning.
DAY_STARTS, DAY_ENDS = 7, 21


def push_to_devices(cursor, notice):
	"""Sends to every device the person turned on. Returns True if any accepted it."""
	cursor.execute('SELECT id, endpoint, p256dh, auth FROM pushSubscriptions WHERE userId = %s', (notice['userId'],))
	devices = cursor.fetchall()
	cursor.execute("SELECT COUNT(*) AS n FROM notices WHERE userId = %s AND seen = 0 AND status <> 'new'", (notice['userId'],))
	badge = cursor.fetchone()['n']
	delivered = False
	for device in devices:
		status = SendPush(device, notice['body'], notice['path'], max(badge, 1), bool(notice['urgent']))
		if status in (200, 201, 202):
			delivered = True
		elif status in (404, 410):
			# The person removed the app or turned notifications off.
			cursor.execute('DELETE FROM pushSubscriptions WHERE id = %s', (device['id'],))
		else:
			logger.warning('Push send failed with status %s', status)
	return delivered


def send_queued():
	"""Sends waiting notifications. An urgent one that reaches no device goes by email."""
	quiet = not DAY_STARTS <= Now().hour < DAY_ENDS
	mail = []
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute("DELETE FROM notices WHERE status <> 'new' AND createdAt < UTC_TIMESTAMP() - INTERVAL 30 DAY")
		cursor.execute("SELECT notices.id, notices.userId, notices.body, notices.path, notices.kind, notices.urgent, users.email FROM notices "
			"JOIN users ON users.id = notices.userId "
			f"WHERE notices.status = 'new' AND {ACTIVE} AND notices.createdAt > UTC_TIMESTAMP() - INTERVAL 1 DAY "
			+ ("AND notices.urgent = 1 " if quiet else "") + "ORDER BY notices.createdAt LIMIT 200")
		for notice in cursor.fetchall():
			# Claim it first so two workers cannot send it twice.
			cursor.execute("UPDATE notices SET status = 'sending' WHERE id = %s AND status = 'new'", (notice['id'],))
			if cursor.rowcount != 1:
				continue
			connection.commit()
			status = 'sent' if push_to_devices(cursor, notice) else 'failed'
			if status == 'failed' and notice['urgent'] and notice['email'] and notice['kind'] != 'safety':
				mail.append((notice['email'], notice['body'], notice['path']))
				status = 'emailed'
			cursor.execute('UPDATE notices SET status = %s WHERE id = %s', (status, notice['id']))
			connection.commit()
		connection.commit()
	finally:
		connection.close()

	site = os.getenv('SITE_URL', 'https://honkingnarwhals.com')
	for email, body, path in mail:
		SendMail(email, 'Honking Narwhals: please check', f'{body}\n\n{site}{path}\n\nTo get these on your phone instead, open {site}/alerts')
