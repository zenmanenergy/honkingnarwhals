from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from Sprint.Finish import finish
from Sprint.GetSprint import get_sprint
from Sprint.Propose import propose
from Sprint.Retro import save_retro
from Sprint.Start import set_task, start
from _Lib.Debugger import Debugger

blueprint = Blueprint('Sprint', __name__)


@blueprint.route('/api/sprint', methods=['GET'])
@cross_origin()
def GetSprint():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_sprint(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/sprint/propose', methods=['GET'])
@cross_origin()
def Propose():
	try:
		authorization = request.headers.get('Authorization', '')
		result = propose(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/sprint/start', methods=['POST'])
@cross_origin()
def Start():
	try:
		authorization = request.headers.get('Authorization', '')
		goal = request.form.get('goal', '')
		tasks = request.form.get('tasks', '')
		days = request.form.get('days', '')
		result = start(authorization, goal, tasks, days)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/sprint/task', methods=['GET'])
@cross_origin()
def SetTask():
	try:
		authorization = request.headers.get('Authorization', '')
		task = request.args.get('task', '')
		on = request.args.get('on', '')
		result = set_task(authorization, task, on)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/sprint/finish', methods=['GET'])
@cross_origin()
def Finish():
	try:
		authorization = request.headers.get('Authorization', '')
		result = finish(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/sprint/retro', methods=['POST'])
@cross_origin()
def SaveRetro():
	try:
		authorization = request.headers.get('Authorization', '')
		helped = request.form.get('helped', '')
		inWay = request.form.get('inWay', '')
		result = save_retro(authorization, helped, inWay)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
