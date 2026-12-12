from _Lib.UUID import NewUUID


def app_row(cursor, user_id):
	cursor.execute('INSERT IGNORE INTO appStatus (id, userId) VALUES (%s, %s)', (NewUUID('APP'), user_id))
