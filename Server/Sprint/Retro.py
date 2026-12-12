import logging

from Member.GetMember import get_member
from Notify.Concern import email_concern, flag_concern
from Notify.Queue import once
from Sprint.Sprints import latest, retro_open
from _Lib.Claude import CheckConcern
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID

logger = logging.getLogger('honkingnarwhals')


def save_retro(authorization, helped, in_way):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	helped, in_way = helped.strip()[:500], in_way.strip()[:500]
	if not member['isStudent'] or not (helped or in_way):
		return {'success': False, 'message': 'Students answer these two questions. Fill in at least one.'}
	try:
		concern = bool(CheckConcern(f'What helped: {helped}\nWhat got in the way: {in_way}'))
	except Exception:
		logger.exception('Concern check failed')
		concern = False

	emails = []
	cursor, connection = ConnectToDatabase()
	try:
		sprint = latest(cursor)
		if not retro_open(sprint):
			return {'success': False, 'message': 'The questions are not open yet.'}
		cursor.execute('SELECT id, concern FROM retroAnswers WHERE sprintId = %s AND userId = %s', (sprint['id'], member['id']))
		old = cursor.fetchone()
		if old:
			cursor.execute('UPDATE retroAnswers SET helped = %s, inWay = %s, concern = %s WHERE id = %s',
				(helped, in_way, 1 if concern or old['concern'] else 0, old['id']))
		else:
			cursor.execute('INSERT INTO retroAnswers (id, sprintId, userId, helped, inWay, concern) VALUES (%s, %s, %s, %s, %s, %s)',
				(NewUUID('RTA'), sprint['id'], member['id'], helped, in_way, 1 if concern else 0))
		if concern and once(cursor, f"retro-concern:{sprint['id']}:{member['id']}"):
			emails = flag_concern(cursor, 'A sprint answer', '/sprint')
		connection.commit()
	finally:
		connection.close()
	email_concern(emails, 'A sprint answer', '/sprint')
	return {'success': True}
