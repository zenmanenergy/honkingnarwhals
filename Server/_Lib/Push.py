import json
import logging
import os

from pywebpush import WebPushException, webpush

logger = logging.getLogger('honkingnarwhals')


def SendPush(subscription, body, path, badge, urgent=False):
	"""Sends one notification. Returns the push service's HTTP status, or 0 if it could not be reached.
	The message is in Apple's declarative form, which the service worker reads too."""
	site = os.getenv('SITE_URL', 'https://honkingnarwhals.com')
	message = {'web_push': 8030, 'notification': {'title': 'Narwhals', 'body': body, 'navigate': f'{site}{path}', 'app_badge': str(badge)}}
	try:
		response = webpush(
			subscription_info={'endpoint': subscription['endpoint'], 'keys': {'p256dh': subscription['p256dh'], 'auth': subscription['auth']}},
			data=json.dumps(message),
			vapid_private_key=os.getenv('VAPID_PRIVATE_KEY'),
			vapid_claims={'sub': os.getenv('VAPID_SUBJECT', 'mailto:steve@roadsteadhighschool.com')},
			ttl=86400,
			headers={'Urgency': 'high' if urgent else 'normal'},
			timeout=10)
		return response.status_code
	except WebPushException as error:
		return error.response.status_code if error.response is not None else 0
	except Exception:
		# Never log the subscription: the address works like a password.
		logger.warning('Push send failed')
		return 0
