from Member.GetMember import get_member
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def get_parts(authorization):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	cursor, connection = ConnectToDatabase()
	try:
		cursor.execute("SELECT parts.id, parts.name, parts.quantity, parts.reason, parts.status, users.firstName, tasks.title AS task "
			"FROM parts LEFT JOIN users ON users.id = parts.requestedBy LEFT JOIN tasks ON tasks.id = parts.taskId "
			"WHERE parts.status <> 'dropped' ORDER BY CASE parts.status WHEN 'needed' THEN 0 WHEN 'ordered' THEN 1 ELSE 2 END, parts.createdAt DESC LIMIT 200")
		return {'success': True, 'parts': cursor.fetchall()}
	finally:
		connection.close()
