import json

from Signup.Approver import not_approver
from Student.SaveStudent import find_or_add_person
from _Lib.Database import ConnectToDatabase
from _Lib.UUID import NewUUID


def approve_family(authorization, request_id):
	"""Admin only. Adds or unlinks the parent. No account is deleted."""
	refused = not_approver(authorization)
	if refused:
		return refused
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT studentId, kind, parentId, details FROM familyRequests WHERE id = %s', (request_id,))
		asked = cursor.fetchone()
		if not asked:
			return {'success': False, 'message': 'That request was already dealt with.'}
		if asked['kind'] == 'remove':
			cursor.execute('DELETE FROM families WHERE parentId = %s AND studentId = %s', (asked['parentId'], asked['studentId']))
		else:
			parent = json.loads(asked['details'])
			parent_id = find_or_add_person(cursor, 'parent', parent['firstName'], parent['lastName'], parent['email'], parent['phone'])
			if parent_id != asked['studentId']:
				cursor.execute('UPDATE users SET canSignIn = 1 WHERE id = %s', (parent_id,))
				cursor.execute('SELECT id FROM families WHERE parentId = %s AND studentId = %s', (parent_id, asked['studentId']))
				if not cursor.fetchone():
					cursor.execute('INSERT INTO families (id, parentId, studentId) VALUES (%s, %s, %s)', (NewUUID('FAM'), parent_id, asked['studentId']))
		cursor.execute('DELETE FROM familyRequests WHERE id = %s', (request_id,))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()


def reject_family(authorization, request_id):
	refused = not_approver(authorization)
	if refused:
		return refused
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM familyRequests WHERE id = %s', (request_id,))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
