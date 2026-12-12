import threading
from datetime import timedelta

from Member.GetMember import get_member
from Meeting.Clock import AsText, Now
from Review.GetReview import read_state
from Review.RunReview import run_review, set_state
from _Lib.Database import ConnectToDatabase
from _Lib.LoggedOut import LoggedOut


def start_review(authorization):
	member = get_member(authorization)
	if not member:
		return LoggedOut()
	if not (member['isMentor'] or member['isAdmin']):
		return {'success': False, 'message': 'Only a mentor or admin can ask for suggestions.'}
	cursor, connection = ConnectToDatabase()
	try:
		state, at = read_state(cursor)
		if state == 'thinking':
			return {'success': True}
		# Limits the API bill if the button is tapped over and over.
		if state == 'ready' and at > AsText(Now() - timedelta(minutes=10)):
			return {'success': False, 'message': 'These suggestions are less than 10 minutes old.'}
		set_state(cursor, 'thinking')
		connection.commit()
	finally:
		connection.close()

	threading.Thread(target=run_review, daemon=True).start()
	return {'success': True}
