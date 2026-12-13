import threading
import os

from dotenv import load_dotenv
from flask import Flask, jsonify
from flask_cors import CORS, cross_origin

load_dotenv()

from Admin.Admin import blueprint as AdminBlueprint
from Avatar.Avatar import blueprint as AvatarBlueprint
from Chat.Chat import blueprint as ChatBlueprint
from Dashboard.Dashboard import blueprint as DashboardBlueprint
from Idea.Idea import blueprint as IdeaBlueprint
from Log.Log import blueprint as LogBlueprint
from Part.Part import blueprint as PartBlueprint
from Meeting.Meeting import blueprint as MeetingBlueprint
from Member.Member import blueprint as MemberBlueprint
from Review.Review import blueprint as ReviewBlueprint
from Notify.Queue import waiting
from Notify.SendQueued import send_queued
from Student.Student import blueprint as StudentBlueprint
from Task.Task import blueprint as TaskBlueprint
from Profile.Profile import blueprint as ProfileBlueprint
from Push.Push import blueprint as PushBlueprint
from User.User import blueprint as UserBlueprint
from Setup.Setup import blueprint as SetupBlueprint
from Signup.Signup import blueprint as SignupBlueprint
from Sprint.Sprint import blueprint as SprintBlueprint

app = Flask(__name__)
# Room for a chat photo. Every field has its own limit where it is used.
app.config['MAX_CONTENT_LENGTH'] = 1024 * 1024
CORS(app)
app.register_blueprint(AdminBlueprint)
app.register_blueprint(AvatarBlueprint)
app.register_blueprint(ChatBlueprint)
app.register_blueprint(SetupBlueprint)
app.register_blueprint(SignupBlueprint)
app.register_blueprint(SprintBlueprint)
app.register_blueprint(DashboardBlueprint)
app.register_blueprint(IdeaBlueprint)
app.register_blueprint(TaskBlueprint)
app.register_blueprint(PushBlueprint)
app.register_blueprint(ProfileBlueprint)
app.register_blueprint(PartBlueprint)


@app.after_request
def send_after(response):
	"""Notifications go out after the change is saved, without making the person wait."""
	if waiting.is_set():
		waiting.clear()
		threading.Thread(target=send_queued, daemon=True).start()
	return response
app.register_blueprint(LogBlueprint)
app.register_blueprint(ReviewBlueprint)
app.register_blueprint(MeetingBlueprint)
app.register_blueprint(MemberBlueprint)
app.register_blueprint(StudentBlueprint)
app.register_blueprint(UserBlueprint)


@app.route('/')
@cross_origin()
def Index():
	return jsonify({'status': 'it works'})


if __name__ == '__main__':
	app.run(host='127.0.0.1', port=int(os.getenv('FLASK_PORT', '5000')), debug=os.getenv('FLASK_ENV') == 'development')
