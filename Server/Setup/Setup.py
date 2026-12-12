from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from Setup.Confirm import confirm
from Setup.GetStatus import get_status
from Setup.Remind import remind
from Setup.SendCheck import send_check
from _Lib.Debugger import Debugger

blueprint = Blueprint('Setup', __name__)


@blueprint.route('/api/setup/status', methods=['GET'])
@cross_origin()
def GetStatus():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_status(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/setup/check', methods=['GET'])
@cross_origin()
def SendCheck():
	try:
		authorization = request.headers.get('Authorization', '')
		user_id = request.args.get('id', '')
		result = send_check(authorization, user_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/setup/confirm', methods=['GET'])
@cross_origin()
def Confirm():
	try:
		authorization = request.headers.get('Authorization', '')
		result = confirm(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/setup/remind', methods=['GET'])
@cross_origin()
def Remind():
	try:
		authorization = request.headers.get('Authorization', '')
		result = remind(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
