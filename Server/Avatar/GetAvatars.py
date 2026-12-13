from Chat.Channels import is_lead
from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

MOST = 100


def get_avatars(authorization, ids):
	"""The pictures of the people asked for, for anyone signed in."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	wanted = [one for one in ids.split(',') if one][:MOST]
	cursor, connection = ConnectToDatabase()
	try:
		pictures = {}
		if wanted:
			marks = ', '.join(['%s'] * len(wanted))
			cursor.execute(f'SELECT userId, image FROM avatars WHERE userId IN ({marks})', wanted)
			pictures = {row['userId']: row['image'] for row in cursor.fetchall()}
		return {'success': True, 'pictures': pictures}
	finally:
		connection.close()


def get_all_avatars(authorization):
	"""Your own picture. Mentors also get everyone's, to look over."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT image FROM avatars WHERE userId = %s', (member['id'],))
		own = cursor.fetchone()
		others = []
		if is_lead(member):
			cursor.execute('SELECT users.id, users.firstName, users.lastName, avatars.image FROM avatars JOIN users ON users.id = avatars.userId '
				'WHERE users.id <> %s ORDER BY avatars.version DESC', (member['id'],))
			others = cursor.fetchall() or []
		return {'success': True, 'mine': own['image'] if own else '', 'others': others}
	finally:
		connection.close()
