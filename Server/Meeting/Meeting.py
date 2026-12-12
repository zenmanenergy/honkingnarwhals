from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from _Lib.Debugger import Debugger
from Meeting.GetMeeting import get_meeting
from Meeting.GetMeetings import get_meetings
from Meeting.SaveRsvp import save_rsvp
from Meeting.SetStatus import set_status
from Meeting.SuggestMeeting import suggest_meeting

blueprint = Blueprint('Meeting', __name__)


@blueprint.route('/api/meetings', methods=['GET'])
@cross_origin()
def GetMeetings():
	try:
		authorization = request.headers.get('Authorization', '')
		start = request.args.get('start', '')
		end = request.args.get('end', '')
		result = get_meetings(authorization, start, end)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/meetings/<string:id>', methods=['GET'])
@cross_origin()
def GetMeeting(id):
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_meeting(authorization, id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/meetings/suggest', methods=['GET'])
@cross_origin()
def SuggestMeeting():
	try:
		authorization = request.headers.get('Authorization', '')
		title = request.args.get('title', '')
		start = request.args.get('start', '')
		end = request.args.get('end', '')
		result = suggest_meeting(authorization, title, start, end)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/meetings/rsvp', methods=['GET'])
@cross_origin()
def SaveRsvp():
	try:
		authorization = request.headers.get('Authorization', '')
		meeting_id = request.args.get('meetingId', '')
		user_id = request.args.get('userId', '')
		answer = request.args.get('answer', '')
		result = save_rsvp(authorization, meeting_id, user_id, answer)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/meetings/status', methods=['GET'])
@cross_origin()
def SetStatus():
	try:
		authorization = request.headers.get('Authorization', '')
		meeting_id = request.args.get('meetingId', '')
		status = request.args.get('status', '')
		result = set_status(authorization, meeting_id, status)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
