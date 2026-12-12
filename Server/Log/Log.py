from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from Log.DeleteLog import delete_log
from Log.GetLogs import get_log, get_logs
from Log.SendLog import send_log
from _Lib.Debugger import Debugger

blueprint = Blueprint('Log', __name__)


@blueprint.route('/api/logs', methods=['GET'])
@cross_origin()
def GetLogs():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_logs(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/logs/<string:id>', methods=['GET'])
@cross_origin()
def GetLog(id):
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_log(authorization, id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


# POST: can be a long text payload.
@blueprint.route('/api/logs/message', methods=['POST'])
@cross_origin()
def SendLog():
	try:
		authorization = request.headers.get('Authorization', '')
		log_id = request.form.get('id', '')
		text = request.form.get('text', '')
		students = request.form.get('students', '')
		result = send_log(authorization, log_id, text, students)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/logs/delete', methods=['GET'])
@cross_origin()
def DeleteLog():
	try:
		authorization = request.headers.get('Authorization', '')
		log_id = request.args.get('id', '')
		result = delete_log(authorization, log_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
