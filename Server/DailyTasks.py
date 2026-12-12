"""Run every 15 minutes by honkingnarwhals-daily.timer. Sends whatever is due, once each."""
import os
from datetime import timedelta

from dotenv import load_dotenv

from Meeting.Clock import Nice, Now
from Meeting.GetMeeting import read_meeting
from Meeting.GetMeetings import add_regular_meetings, add_usual_answers
from Notify.Queue import has_app, mentor_ids, once, parent_ids, queue
from Notify.SendQueued import DAY_ENDS, DAY_STARTS, send_queued
from Review.RunReview import run_review
from Schedule.KeyDates import read_dates
from Sprint.Sprints import day, latest, retro_open
from Task.AssignTask import assign_task
from _Lib.Database import ConnectToDatabase
from _Lib.Mail import SendMail

EVENING = 17


def meetings_between(cursor, start, end):
	cursor.execute("SELECT id FROM meetings WHERE status <> 'cancelled' AND startsAt >= %s AND startsAt < %s ORDER BY startsAt", (str(start), str(end)))
	return [read_meeting(cursor, row['id']) for row in cursor.fetchall()]


def coming_students(meeting):
	return [a for a in meeting['answers'] if a['answer'] == 'coming' and not a['isAdult']]


def log_prompts(cursor, now):
	"""From 15 minutes before a session ends, ask the students there to log what they did."""
	cursor.execute("SELECT id FROM meetings WHERE status = 'confirmed' AND endsAt >= %s AND endsAt <= %s",
		(str(now - timedelta(hours=2)), str(now + timedelta(minutes=15))))
	for row in cursor.fetchall():
		for student in coming_students(read_meeting(cursor, row['id'])):
			if once(cursor, f"log:{row['id']}:{student['userId']}"):
				queue(cursor, [student['userId']], 'what did you work on today? One line is enough.', '/log', urgent=now.hour < 22, email=False)


def roll_call(cursor, today):
	"""Morning of a session: tell mentors who is expected."""
	for meeting in meetings_between(cursor, today, today + timedelta(days=1)):
		if meeting['status'] == 'confirmed' and once(cursor, f"roll:{meeting['id']}"):
			names = ', '.join(a['firstName'] for a in coming_students(meeting)) or 'nobody yet'
			queue(cursor, mentor_ids(cursor), f"today {meeting['startsAt'][11:]}: {names}. Adults {meeting['adults']}, screened {meeting['screenedAdults']}.",
				f"/calendar?meeting={meeting['id']}", kind='lead')


def rsvp_asks(cursor, today):
	"""One or two days ahead, ask anyone who has not answered. A parent is asked if the student has not set up the app."""
	for meeting in meetings_between(cursor, today + timedelta(days=1), today + timedelta(days=3)):
		answered = {a['userId'] for a in meeting['answers']}
		cursor.execute('SELECT id, firstName FROM users WHERE isStudent = 1')
		for student in cursor.fetchall():
			if student['id'] in answered or not once(cursor, f"rsvp:{meeting['id']}:{student['id']}"):
				continue
			has_own = has_app(cursor, student['id'])
			for person in [student['id']] if has_own else parent_ids(cursor, student['id']):
				if has_app(cursor, person):
					who = 'are you' if has_own else f"is {student['firstName']}"
					queue(cursor, [person], f"{who} coming {Nice(meeting['startsAt'])}?", f"/calendar?meeting={meeting['id']}",
						kind='schedule')


def adult_gaps(cursor, today):
	"""Today's and tomorrow's sessions with students coming but too few adults."""
	for meeting in meetings_between(cursor, today, today + timedelta(days=2)):
		if not coming_students(meeting) or meeting['screenedAdults'] >= 2 or not once(cursor, f"adults:{meeting['id']}"):
			continue
		path, when = f"/calendar?meeting={meeting['id']}", Nice(meeting['startsAt'])
		queue(cursor, mentor_ids(cursor), f"{when} has {meeting['screenedAdults']} screened adults signed up", path, kind='lead')
		if not meeting['adults']:
			for parent in parent_ids(cursor):
				if has_app(cursor, parent):
					queue(cursor, [parent], f'students are coming {when} with no adult. Can you?', path, kind='schedule')


def tomorrow_tasks(cursor, today, mail):
	"""Each student coming to a confirmed session tomorrow gets a task, by notification or else email."""
	for meeting in meetings_between(cursor, today + timedelta(days=1), today + timedelta(days=2)):
		if meeting['status'] != 'confirmed':
			continue
		for student in coming_students(meeting):
			if not once(cursor, f"tomorrow:{meeting['id']}:{student['userId']}"):
				continue
			task = assign_task(cursor, student['userId'], actor=student['userId'])
			if not task or queue(cursor, [student['userId']], f"your task for tomorrow is {task['title']}", f"/tasks?task={task['id']}"):
				continue
			cursor.execute('SELECT email FROM users WHERE id = %s', (student['userId'],))
			email = cursor.fetchone()['email']
			if email:
				mail.append((email, student['firstName'], task['title']))


def task_nudges(cursor, today):
	"""Due dates, and anything left stuck or unchecked."""
	cursor.execute("SELECT tasks.id, tasks.title, tasks.dueDate, taskPeople.userId FROM tasks JOIN taskPeople ON taskPeople.taskId = tasks.id "
		"WHERE tasks.status IN ('todo', 'doing') AND tasks.dueDate IS NOT NULL AND tasks.dueDate <= %s", (str(today + timedelta(days=1)),))
	for task in cursor.fetchall():
		if once(cursor, f"due:{task['dueDate']}:{task['id']}:{task['userId']}"):
			word = 'overdue' if str(task['dueDate']) < str(today) else 'due soon'
			queue(cursor, [task['userId']], f"{word}: {task['title']}", f"/tasks?task={task['id']}")

	cursor.execute("SELECT COUNT(*) AS n FROM tasks WHERE status = 'stuck' AND statusAt < UTC_TIMESTAMP() - INTERVAL 2 DAY")
	stuck = cursor.fetchone()['n']
	cursor.execute("SELECT COUNT(*) AS n FROM tasks WHERE status = 'check' AND statusAt < UTC_TIMESTAMP() - INTERVAL 1 DAY")
	checks = cursor.fetchone()['n']
	cursor.execute("SELECT COUNT(*) AS n FROM parts WHERE status = 'needed' AND createdAt < UTC_TIMESTAMP() - INTERVAL 2 DAY")
	parts = cursor.fetchone()['n']
	# Every other day at most.
	if (stuck or checks or parts) and once(cursor, f'waiting:{today.toordinal() // 2}'):
		queue(cursor, mentor_ids(cursor), f'waiting on someone: {stuck} stuck, {checks} to check, {parts} parts to order', '/tasks', kind='lead')


def sprint_nudges(cursor, today):
	"""Ask students the two questions as a sprint ends, and remind mentors to close it."""
	sprint = latest(cursor)
	if not sprint or sprint['status'] != 'active':
		return
	if retro_open(sprint) and once(cursor, f"retro:{sprint['id']}"):
		cursor.execute('SELECT id FROM users WHERE isStudent = 1')
		queue(cursor, [row['id'] for row in cursor.fetchall()], 'the sprint is ending. What helped, and what got in the way?', '/sprint', kind='tasks', email=False)
	if today > day(sprint['endsOn']) and once(cursor, f"sprint-end:{sprint['id']}"):
		queue(cursor, mentor_ids(cursor), 'the sprint is over. Finish it to get the review.', '/sprint', kind='lead')


def key_dates(cursor, today):
	cursor.execute('SELECT id FROM users WHERE canSignIn = 1')
	everyone = [row['id'] for row in cursor.fetchall()]
	for day, name in read_dates(cursor):
		days = (day - today).days
		if days in (7, 1) and once(cursor, f'date:{day}:{days}:{name}'):
			queue(cursor, everyone, f"{name} is {'tomorrow' if days == 1 else 'in a week'} ({day:%b} {day.day})", '/calendar', kind='team')


def week_ahead(cursor, today):
	"""Sunday evening: this week's sessions, last week's finished tasks and the next key date."""
	if not once(cursor, f'week:{today}'):
		return
	sessions = [f"{Nice(m['startsAt'])} {m['title']} ({m['status']})" for m in meetings_between(cursor, today + timedelta(days=1), today + timedelta(days=8))]
	cursor.execute("SELECT COUNT(*) AS n FROM tasks WHERE status = 'done' AND statusAt > UTC_TIMESTAMP() - INTERVAL 7 DAY")
	lines = ['this week:'] + (sessions[:5] or ['no sessions']) + [f"Tasks finished last week: {cursor.fetchone()['n']}"]
	later = [(day, name) for day, name in read_dates(cursor) if day > today]
	if later:
		day, name = min(later)
		lines.append(f'{name} in {(day - today).days} days')
	cursor.execute('SELECT id FROM users WHERE canSignIn = 1')
	queue(cursor, [row['id'] for row in cursor.fetchall()], '\n'.join(lines), '/calendar', kind='team')


def weekly_review(site):
	count = run_review()
	if not count:
		return
	cursor, connection = ConnectToDatabase()
	try:
		sent = queue(cursor, mentor_ids(cursor), f'Claude has {count} suggestions about the schedule and tasks', '/review', kind='lead')
		cursor.execute("SELECT id, email FROM users WHERE (isMentor = 1 OR isAdmin = 1) AND canSignIn = 1 AND email <> ''")
		emails = [row['email'] for row in cursor.fetchall() if row['id'] not in sent]
		connection.commit()
	finally:
		connection.close()
	for email in emails:
		SendMail(email, 'Claude has suggestions for the team', f'Suggestions about the schedule and tasks are waiting ({count}).\n\n{site}/review')


def main():
	load_dotenv()
	now = Now()
	today = now.date()
	mail = []
	review = False
	cursor, connection = ConnectToDatabase()
	try:
		add_regular_meetings(cursor)
		add_usual_answers(cursor)
		log_prompts(cursor, now)
		if DAY_STARTS <= now.hour < DAY_ENDS:
			roll_call(cursor, today)
			key_dates(cursor, today)
			if now.hour >= EVENING:
				rsvp_asks(cursor, today)
				tomorrow_tasks(cursor, today, mail)
				adult_gaps(cursor, today)
				task_nudges(cursor, today)
				sprint_nudges(cursor, today)
				if now.weekday() == 6:
					week_ahead(cursor, today)
					review = once(cursor, f'review:{today}')
		cursor.execute('DELETE FROM reminders WHERE createdAt < UTC_TIMESTAMP() - INTERVAL 400 DAY')
		connection.commit()
	finally:
		connection.close()

	site = os.getenv('SITE_URL', 'https://honkingnarwhals.com')
	for email, name, title in mail:
		SendMail(email, 'Your robotics task for tomorrow', f'{name}, your task for tomorrow: {title}\n\n{site}/tasks\n\nCannot make it? {site}/calendar')
	if review:
		weekly_review(site)
	send_queued()


if __name__ == '__main__':
	main()
