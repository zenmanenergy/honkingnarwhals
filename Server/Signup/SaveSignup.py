from Signup.SaveMentor import save_mentor
from Student.SaveStudent import save_student


def save_signup(data):
	"""The public sign-up forms. Both post to one address, so one rate limit covers them."""
	return save_mentor(data) if data.get('kind') == 'mentor' else save_student(data)
