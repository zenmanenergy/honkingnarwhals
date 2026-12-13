import json

from Meeting.Clock import Now
from Member.GetMember import get_member
from Notify.Queue import once, queue
from Student.SaveStudent import EMAIL
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID

MOST_WAITING = 3


def failed(message):
	return {'success': False, 'message': message}


def ask(cursor, member, kind, parent_id, details):
	cursor.execute('SELECT COUNT(*) AS total FROM familyRequests WHERE studentId = %s', (member['id'],))
	if cursor.fetchone()['total'] >= MOST_WAITING:
		return failed('You already have requests waiting. Ask a mentor to look at them.')
	cursor.execute('INSERT INTO familyRequests (id, studentId, kind, parentId, details) VALUES (%s, %s, %s, %s, %s)',
		(NewUUID('FRQ'), member['id'], kind, parent_id, json.dumps(details)))
	if once(cursor, f"family:{member['id']}:{Now():%Y-%m-%d %H}"):
		cursor.execute('SELECT id FROM users WHERE isAdmin = 1')
		queue(cursor, [row['id'] for row in cursor.fetchall()], 'a family change is waiting for approval', '/approvals', kind='direct')
	return {'success': True}


def request_parent(authorization, first, last, email, phone):
	"""A student asks for a parent to be added."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not member['isStudent']:
		return failed('Only a student can ask for this.')
	first, last, email, phone = first.strip(), last.strip(), email.strip().lower(), phone.strip()
	if not first or not last or not EMAIL.match(email):
		return failed('A first name, last name and email address are needed.')
	if max(len(first), len(last)) > 100 or len(email) > 255 or len(phone) > 30:
		return failed('One of the fields is too long.')
	cursor, connection = ConnectToDatabase()
	try:
		result = ask(cursor, member, 'add', None, {'firstName': first, 'lastName': last, 'email': email, 'phone': phone})
		connection.commit()
		return result
	finally:
		connection.close()


def request_removal(authorization, parent_id):
	"""A student asks for a parent to be unlinked. Nothing changes until an admin agrees."""
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT users.firstName, users.lastName, users.email, users.phone FROM families JOIN users ON users.id = families.parentId '
			'WHERE families.studentId = %s AND families.parentId = %s', (member['id'], parent_id))
		parent = cursor.fetchone()
		if not parent:
			return failed('That person is not listed as your parent.')
		cursor.execute("SELECT id FROM familyRequests WHERE studentId = %s AND parentId = %s", (member['id'], parent_id))
		if cursor.fetchone():
			return failed('That is already waiting for approval.')
		result = ask(cursor, member, 'remove', parent_id, parent)
		connection.commit()
		return result
	finally:
		connection.close()


def cancel_request(authorization, request_id):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM familyRequests WHERE id = %s AND studentId = %s', (request_id, member['id']))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
