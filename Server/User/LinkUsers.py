from Admin.GetSession import get_session
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut
from _Lib.UUID import NewUUID


def link_users(authorization, parent_id, student_id):
	"""Admin only. Records that parent_id is a parent of student_id."""
	if not get_session(authorization):
		return LoggedOut()

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('SELECT id FROM users WHERE (id = %s AND isParent = 1) OR (id = %s AND isStudent = 1)', (parent_id, student_id))
		if parent_id == student_id or len(cursor.fetchall()) != 2:
			return {'success': False, 'message': 'A link needs one parent and one student.'}
		cursor.execute('SELECT id FROM families WHERE parentId = %s AND studentId = %s', (parent_id, student_id))
		if not cursor.fetchone():
			cursor.execute('INSERT INTO families (id, parentId, studentId) VALUES (%s, %s, %s)', (NewUUID('FAM'), parent_id, student_id))
			connection.commit()
		return {'success': True}
	finally:
		connection.close()


def unlink_users(authorization, parent_id, student_id):
	"""Admin only. Removes the link, not the people."""
	if not get_session(authorization):
		return LoggedOut()

	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute('DELETE FROM families WHERE parentId = %s AND studentId = %s', (parent_id, student_id))
		connection.commit()
		return {'success': True}
	finally:
		connection.close()
