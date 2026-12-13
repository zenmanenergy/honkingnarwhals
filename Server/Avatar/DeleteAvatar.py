from Chat.Channels import is_lead
from Member.GetMember import get_member
from Notify.Queue import queue
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def delete_avatar(authorization, user_id=''):
	"""Your own picture, or anyone's if you are a mentor."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	user_id = user_id or member['id']
	if user_id != member['id'] and not is_lead(member):
		return {'success': False, 'message': 'Only a mentor can remove that.'}
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM avatars WHERE userId = %s', (user_id,))
		if cursor.rowcount and user_id != member['id']:
			queue(cursor, [user_id], 'a mentor removed your chat picture. Choose another one.', '/pictures', kind='direct', email=False)
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
