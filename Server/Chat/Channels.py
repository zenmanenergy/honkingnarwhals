from Chat.Private import conversations, people_for
from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut

# Who is in each channel. Mentors and admins are in all of them; there are private chats are in Private.py.
# post: who may write there, where that is not everyone in it.
CHANNELS = {
	'team': {'name': 'Students and mentors', 'roles': ('isStudent',)},
	'adults': {'name': 'Parents and mentors', 'roles': ('isParent',)},
	'all': {'name': 'Announcements', 'roles': ('isStudent', 'isParent'), 'post': 'mentors'}
}


def is_lead(member):
	return bool(member['isMentor'] or member['isAdmin'])


def can_read(member, channel):
	return channel in CHANNELS and (is_lead(member) or any(member[role] for role in CHANNELS[channel]['roles']))


def can_post(member, channel):
	return can_read(member, channel) and (is_lead(member) or CHANNELS[channel].get('post') != 'mentors')


def member_ids(cursor, channel):
	roles = ' OR '.join(f'{role} = 1' for role in CHANNELS[channel]['roles'] + ('isMentor', 'isAdmin'))
	cursor.execute(f'SELECT id FROM users WHERE {roles}')
	return [row['id'] for row in cursor.fetchall()]


def unread_count(cursor, member, channel):
	cursor.execute('SELECT readAt FROM chatReads WHERE userId = %s AND channel = %s', (member['id'], channel))
	read = cursor.fetchone()
	cursor.execute('SELECT COUNT(*) AS n FROM chatMessages WHERE channel = %s AND sentAt > %s AND removedBy IS NULL AND (userId IS NULL OR userId <> %s)',
		(channel, read['readAt'] if read else 0, member['id']))
	return cursor.fetchone()['n']


def get_channels(authorization):
	"""Your channels, with how many messages you have not read."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		channels = []
		cursor.execute('SELECT kind FROM notifyMutes WHERE userId = %s', (member['id'],))
		muted = {row['kind'] for row in cursor.fetchall()}
		for key, channel in CHANNELS.items():
			if not can_read(member, key):
				continue
			channels.append({'id': key, 'name': channel['name'], 'unread': unread_count(cursor, member, key), 'canPost': can_post(member, key), 'muted': f'c-{key}' in muted})
		private = conversations(cursor, member)
		for chat in private:
			chat['unread'] = unread_count(cursor, member, chat['id'])
			chat['muted'] = 'c-direct' in muted
		return {'success': True, 'lead': is_lead(member), 'channels': channels, 'private': private, 'people': people_for(cursor, member)}
	finally:
		connection.close()
