from datetime import datetime
from zoneinfo import ZoneInfo

FORMAT = '%Y-%m-%dT%H:%M'


def Now():
	"""Current Norfolk wall-clock time, matching how meeting times are stored."""
	return datetime.now(ZoneInfo('America/New_York')).replace(tzinfo=None)


def AsText(value):
	"""Database value to 'YYYY-MM-DDTHH:MM'."""
	return str(value).replace(' ', 'T')[:16]


def Nice(value):
	"""A database time as people read it: 'Fri Dec 18 17:00'."""
	moment = datetime.strptime(AsText(value), FORMAT)
	return f'{moment:%a %b} {moment.day} {moment:%H:%M}'
