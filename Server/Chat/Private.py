"""Private chats. Any with a student in it has a second screened mentor and can be read by that student's parents.
(A student's chat with their own parent is family: no mentor is added.) Such a chat only takes messages while each
student has a parent with the app, and nothing in it can be removed."""
from Notify.Queue import ACTIVE, has_app
from _Lib.UUID import NewUUID

PERSON = 'users.id, users.firstName, users.lastName, users.isStudent, users.isParent, users.isMentor, users.isAdmin, users.isScreened'


def channel_for(a, b):
	return 'd.' + '.'.join(sorted((a, b)))


def pair_of(channel):
	parts = channel.split('.')
	return parts[1:] if len(parts) == 3 and parts[0] == 'd' and parts[1] < parts[2] else None


def person(cursor, user_id):
	cursor.execute(f'SELECT {PERSON} FROM users WHERE users.id = %s AND {ACTIVE}', (user_id,))
	return cursor.fetchone()


def anyone(cursor, user_id):
	"""For reading: a chat stays readable after someone's sign-in is turned off or their account is removed."""
	cursor.execute(f'SELECT {PERSON} FROM users WHERE users.id = %s', (user_id,))
	return cursor.fetchone() or {'id': user_id, 'firstName': 'Former', 'lastName': 'member', 'gone': True,
		'isStudent': 0, 'isParent': 0, 'isMentor': 0, 'isAdmin': 0, 'isScreened': 0}


def is_family(cursor, one, two):
	"""A student and their own parent."""
	for student, adult in ((one, two), (two, one)):
		if student['isStudent'] and any(parent['id'] == adult['id'] for parent in parents_of(cursor, student['id'])):
			return True
	return False


def needs_mentor(cursor, one, two):
	return bool(one['isStudent'] or two['isStudent']) and not is_family(cursor, one, two)


def second_mentor(cursor, channel):
	"""The screened mentor who is also in this chat: the one already there while they still qualify,
	otherwise whoever is in the fewest, preferring people who are not a parent of either student. None if nobody can."""
	pair = pair_of(channel)
	cursor.execute(f'SELECT {PERSON} FROM users WHERE {ACTIVE} AND users.isScreened = 1 AND (users.isMentor = 1 OR users.isAdmin = 1) ORDER BY users.firstName, users.id')
	able = [user for user in cursor.fetchall() if user['id'] not in pair and has_app(cursor, user['id'])]
	cursor.execute('SELECT userId FROM chatMentors WHERE channel = %s', (channel,))
	there = cursor.fetchone()
	for user in able:
		if there and user['id'] == there['userId']:
			return user
	ranked = []
	for user in able:
		related = any(parent['id'] == user['id'] for student in pair for parent in parents_of(cursor, student))
		cursor.execute('SELECT COUNT(*) AS n FROM chatMentors WHERE userId = %s', (user['id'],))
		ranked.append((related, cursor.fetchone()['n'], len(ranked), user))
	return min(ranked)[3] if ranked else None


def keep_mentor(cursor, channel, mentor_id):
	cursor.execute('SELECT userId FROM chatMentors WHERE channel = %s', (channel,))
	there = cursor.fetchone()
	if not there:
		cursor.execute('INSERT IGNORE INTO chatMentors (id, channel, userId) VALUES (%s, %s, %s)', (NewUUID('CMN'), channel, mentor_id))
	elif there['userId'] != mentor_id:
		cursor.execute('UPDATE chatMentors SET userId = %s WHERE channel = %s', (mentor_id, channel))


def parents_of(cursor, student_id):
	"""The parents who can sign in, and so can actually read."""
	cursor.execute(f'SELECT users.id, users.firstName FROM families JOIN users ON users.id = families.parentId WHERE families.studentId = %s AND {ACTIVE}', (student_id,))
	return cursor.fetchall()


def label(user):
	return f"{user['firstName']} {(user['lastName'] or '')[:1]}".strip()


def blocked(cursor, one, two):
	"""Why these two may not message each other, or '' if they may."""
	if not one or not two or one['id'] == two['id']:
		return 'That person is not available.'
	students = [u for u in (one, two) if u['isStudent']]
	if not students:
		return ''
	if len(students) == 1:
		student = students[0]
		adult = two if student is one else one
		if any(parent['id'] == adult['id'] for parent in parents_of(cursor, student['id'])):
			return ''
		if not (adult['isMentor'] or adult['isAdmin']):
			return 'Students can privately message only students, mentors and their own parents.'
		if not adult['isScreened']:
			return 'A mentor has to be marked as screened before private messages with students.'
	if not all(any(has_app(cursor, parent['id']) for parent in parents_of(cursor, student['id'])) for student in students):
		return 'Private messages need a parent who has the app with notifications on.'
	if needs_mentor(cursor, one, two) and not second_mentor(cursor, channel_for(one['id'], two['id'])):
		return 'Private messages need a second screened mentor who has the app.'
	return ''


def access(cursor, member, channel):
	"""None if this person may not see the chat, else how they see it."""
	pair = pair_of(channel)
	if not pair:
		return None
	people = [anyone(cursor, user_id) for user_id in pair]
	students = [u for u in people if u['isStudent']]
	third = second_mentor(cursor, channel) if needs_mentor(cursor, *people) else None
	inside = people + ([third] if third else [])
	mine = any(u['id'] == member['id'] for u in inside)
	children = {child['id'] for child in member['children']}
	watching = ''
	if not mine:
		if any(u['id'] in children for u in students):
			watching = 'parent'
		elif (students or any(u.get('gone') for u in people)) and member['isAdmin'] and not is_family(cursor, *people):
			watching = 'admin'
		elif students and (member['isMentor'] or member['isAdmin']):
			# Another mentor only sees a chat that someone has reported.
			cursor.execute('SELECT 1 AS ok FROM chatMessages WHERE channel = %s AND reported = 1 LIMIT 1', (channel,))
			watching = 'report' if cursor.fetchone() else ''
		if not watching:
			return None
	why_not = blocked(cursor, person(cursor, pair[0]), person(cursor, pair[1])) if mine else 'You can read this chat but not write in it.'
	note = ''
	if students:
		names = [p['firstName'] for student in students for p in parents_of(cursor, student['id'])]
		also = f"{label(third)} is in this chat too. " if third else ''
		note = f"{also}Parents can read it{': ' + ', '.join(names) if names else ''}. Nothing can be removed."
	others = [label(u) for u in inside if u['id'] != member['id']]
	return {'mine': mine, 'students': bool(students), 'canPost': mine and not why_not, 'note': (why_not or note) if mine else why_not,
		'name': ' and '.join(others), 'ids': [u['id'] for u in inside], 'mentorId': third['id'] if third else ''}


def conversations(cursor, member):
	"""Private chats this person is in, or may read."""
	cursor.execute("SELECT channel, MAX(sentAt) AS latest FROM chatMessages WHERE channel LIKE 'd.%%' GROUP BY channel ORDER BY latest DESC LIMIT 300")
	found = []
	for row in cursor.fetchall():
		how = access(cursor, member, row['channel'])
		if how:
			found.append({'id': row['channel'], **how})
	return found


def people_for(cursor, member):
	"""Who you can start a private chat with, and what to tell you before the first message."""
	me = person(cursor, member['id'])
	cursor.execute(f'SELECT {PERSON} FROM users WHERE {ACTIVE} AND users.id <> %s ORDER BY users.firstName, users.lastName', (member['id'],))
	found = []
	for user in cursor.fetchall():
		if blocked(cursor, me, user):
			continue
		channel = channel_for(member['id'], user['id'])
		note = ''
		if me['isStudent'] or user['isStudent']:
			third = second_mentor(cursor, channel) if needs_mentor(cursor, me, user) else None
			also = f"{label(third)} will be in this chat too. " if third else ''
			note = f'{also}Parents can read it, and nothing can be removed.'
		found.append({'id': channel, 'name': label(user), 'note': note,
			'role': 'mentor' if user['isMentor'] or user['isAdmin'] else 'student' if user['isStudent'] else 'parent'})
	return found
