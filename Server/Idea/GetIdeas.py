import json

from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def get_ideas(authorization):
	"""Students see their own ideas; mentors and admins see all."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	lead = member['isMentor'] or member['isAdmin']
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute(
			'SELECT ideas.id, ideas.title, ideas.status, users.firstName FROM ideas JOIN users ON users.id = ideas.userId '
			+ ('' if lead else 'WHERE ideas.userId = %s ') + 'ORDER BY ideas.updatedAt DESC LIMIT 100',
			() if lead else (member['id'],))
		return {'success': True, 'ideas': cursor.fetchall()}
	finally:
		connection.close()


def get_idea(authorization, idea_id):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT id, userId, title, status, choices, plan, draft, sources FROM ideas WHERE id = %s', (idea_id,))
		idea = cursor.fetchone()
		if not idea or not (idea['userId'] == member['id'] or member['isMentor'] or member['isAdmin']):
			return {'success': False, 'message': 'That idea is not available.'}
		idea['mine'] = idea.pop('userId') == member['id']
		for key in ('choices', 'draft', 'sources'):
			idea[key] = json.loads(idea[key]) if idea[key] else []
		cursor.execute('SELECT role, body FROM ideaMessages WHERE ideaId = %s ORDER BY seq', (idea_id,))
		idea['messages'] = cursor.fetchall()
		return {'success': True, 'idea': idea}
	finally:
		connection.close()
