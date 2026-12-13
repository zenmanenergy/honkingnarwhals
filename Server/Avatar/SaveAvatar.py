import base64
import binascii
import time

from Meeting.Clock import Now
from Member.GetMember import get_member
from Notify.Queue import mentor_ids, once, queue
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID

PREFIX = 'data:image/jpeg;base64,'
MAXIMUM_BYTES = 30 * 1024


def is_jpeg(image):
	"""Only a small JPEG, which is what the page makes. Nothing else can be stored here."""
	if not image.startswith(PREFIX) or len(image) > MAXIMUM_BYTES * 2:
		return False
	try:
		data = base64.b64decode(image[len(PREFIX):], validate=True)
	except (binascii.Error, ValueError):
		return False
	return len(data) <= MAXIMUM_BYTES and data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9')


def save_avatar(authorization, image):
	"""Your own picture only. Mentors are told when a student changes theirs."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not is_jpeg(image):
		return {'success': False, 'message': 'That picture could not be used.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM avatars WHERE userId = %s', (member['id'],))
		cursor.execute('INSERT INTO avatars (id, userId, image, version) VALUES (%s, %s, %s, %s)',
			(NewUUID('AVA'), member['id'], image, time.time_ns() // 1000))
		# At most one notice an hour for each student.
		if member['isStudent'] and once(cursor, f"picture:{member['id']}:{Now():%Y-%m-%d %H}"):
			queue(cursor, mentor_ids(cursor), f"{member['firstName']} added a new chat picture.", '/pictures',
				skip=member['id'], kind='lead', email=False, named=False)
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
