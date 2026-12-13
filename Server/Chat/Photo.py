import base64
import binascii

from Chat.Channels import can_read
from Chat.Private import access
from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

PREFIX = 'data:image/jpeg;base64,'
# The page shrinks every photo to fit under this.
MAXIMUM_LENGTH = 300_000
MAXIMUM_SIDE = 2000


def is_photo(image, width, height):
	"""Only a JPEG of the size the page makes, with sensible dimensions."""
	if not image.startswith(PREFIX) or len(image) > MAXIMUM_LENGTH:
		return False
	if not all(side.isascii() and side.isdigit() and 0 < int(side) <= MAXIMUM_SIDE for side in (width, height)):
		return False
	try:
		data = base64.b64decode(image[len(PREFIX):], validate=True)
	except (binascii.Error, ValueError):
		return False
	return data.startswith(b'\xff\xd8\xff') and data.endswith(b'\xff\xd9')


def get_photo(authorization, message_id):
	"""One photo, for someone who can read the chat it is in. A removed message's photo is not served."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT chatMessages.channel, chatPhotos.image FROM chatPhotos JOIN chatMessages ON chatMessages.id = chatPhotos.messageId '
			'WHERE chatMessages.id = %s AND chatMessages.removedBy IS NULL', (message_id,))
		photo = cursor.fetchone()
		if not photo or not (access(cursor, member, photo['channel']) or can_read(member, photo['channel'])):
			return {'success': False, 'message': 'That photo is not available.'}
		return {'success': True, 'image': photo['image']}
	finally:
		connection.close()
