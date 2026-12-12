import logging
import os
import smtplib
import ssl
from email.message import EmailMessage

logger = logging.getLogger('honkingnarwhals')


def SendMail(to, subject, body):
	"""Sends through the SMTP server in .env. Port 465 uses TLS from the start, anything else uses STARTTLS."""
	message = EmailMessage()
	message['From'] = os.getenv('MAIL_FROM') or os.getenv('SMTP_USER')
	message['To'] = to
	message['Subject'] = subject
	message.set_content(body)

	host = os.getenv('SMTP_HOST')
	port = int(os.getenv('SMTP_PORT', '587'))
	context = ssl.create_default_context()
	try:
		if port == 465:
			server = smtplib.SMTP_SSL(host, port, timeout=20, context=context)
		else:
			server = smtplib.SMTP(host, port, timeout=20)
		with server:
			if port != 465:
				server.starttls(context=context)
			server.login(os.getenv('SMTP_USER'), os.getenv('SMTP_PASSWORD'))
			server.send_message(message)
	except Exception:
		logger.exception('Sending mail failed')
