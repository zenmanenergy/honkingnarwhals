import os

import mysql.connector


def ConnectToDatabase():
	"""Returns (cursor, connection). Rows come back as dictionaries. The caller closes the connection."""
	connection = mysql.connector.connect(
		host=os.getenv('DATABASE_HOST', 'localhost'),
		user=os.getenv('DATABASE_USER'),
		password=os.getenv('DATABASE_PASSWORD'),
		database=os.getenv('DATABASE_NAME', 'honkingnarwhals'),
		charset='utf8mb4'
	)
	return connection.cursor(dictionary=True, buffered=True), connection
