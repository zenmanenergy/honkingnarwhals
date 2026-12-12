import os


def over_limit(cursor, user_id):
	"""Student messages per person and for the whole team per day, which caps the API bill."""
	ideas = ("SELECT COUNT(*) AS n FROM ideaMessages JOIN ideas ON ideas.id = ideaMessages.ideaId "
		"WHERE ideaMessages.role = 'student' AND DATE(ideaMessages.createdAt) = DATE(UTC_TIMESTAMP())")
	logs = "SELECT COUNT(*) AS n FROM logMessages WHERE role = 'student' AND DATE(createdAt) = DATE(UTC_TIMESTAMP())"

	def count(query, values=()):
		cursor.execute(query, values)
		return cursor.fetchone()['n']

	mine = count(ideas + ' AND ideas.userId = %s', (user_id,)) + count(logs + ' AND userId = %s', (user_id,))
	if mine >= int(os.getenv('AI_DAILY_PERSON_LIMIT', '30')):
		return True
	return count(ideas) + count(logs) >= int(os.getenv('AI_DAILY_TEAM_LIMIT', '200'))
