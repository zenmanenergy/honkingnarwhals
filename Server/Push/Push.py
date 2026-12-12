from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from Push.SendMessage import send_message
from Push.Settings import get_status, mark_seen, send_test, set_mute
from Push.Subscribe import subscribe, unsubscribe
from _Lib.Debugger import Debugger

blueprint = Blueprint('Push', __name__)


@blueprint.route('/api/push/status', methods=['GET'])
@cross_origin()
def GetStatus():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_status(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


# POST: the subscription keys stay out of access logs.
@blueprint.route('/api/push/subscribe', methods=['POST'])
@cross_origin()
def Subscribe():
	try:
		authorization = request.headers.get('Authorization', '')
		endpoint = request.form.get('endpoint', '')
		p256dh = request.form.get('p256dh', '')
		auth = request.form.get('auth', '')
		result = subscribe(authorization, endpoint, p256dh, auth)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/push/unsubscribe', methods=['POST'])
@cross_origin()
def Unsubscribe():
	try:
		authorization = request.headers.get('Authorization', '')
		endpoint = request.form.get('endpoint', '')
		result = unsubscribe(authorization, endpoint)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/push/mute', methods=['GET'])
@cross_origin()
def SetMute():
	try:
		authorization = request.headers.get('Authorization', '')
		kind = request.args.get('kind', '')
		on = request.args.get('on', '')
		result = set_mute(authorization, kind, on)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/push/send', methods=['GET'])
@cross_origin()
def SendMessage():
	try:
		authorization = request.headers.get('Authorization', '')
		text = request.args.get('text', '')
		students = request.args.get('students', '')
		path = request.args.get('path', '/tasks')
		result = send_message(authorization, text, students, path)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/push/test', methods=['GET'])
@cross_origin()
def SendTest():
	try:
		authorization = request.headers.get('Authorization', '')
		result = send_test(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/push/seen', methods=['GET'])
@cross_origin()
def MarkSeen():
	try:
		authorization = request.headers.get('Authorization', '')
		installed = request.args.get('installed', '')
		result = mark_seen(authorization, installed)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
