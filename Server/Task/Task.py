from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from _Lib.Debugger import Debugger
from Task.GetTasks import get_tasks
from Task.SaveSetting import save_setting
from Task.SaveTask import save_task
from Task.SaveUsual import save_usual
from Task.TaskAction import task_action

blueprint = Blueprint('Task', __name__)


@blueprint.route('/api/tasks', methods=['GET'])
@cross_origin()
def GetTasks():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_tasks(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/tasks/action', methods=['GET'])
@cross_origin()
def TaskAction():
	try:
		authorization = request.headers.get('Authorization', '')
		action = request.args.get('action', '')
		task_id = request.args.get('id', '')
		value = request.args.get('value', '')
		result = task_action(authorization, action, task_id, value)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/tasks/save', methods=['GET'])
@cross_origin()
def SaveTask():
	try:
		authorization = request.headers.get('Authorization', '')
		action = request.args.get('action', '')
		task_id = request.args.get('id', '')
		title = request.args.get('title', '')
		skill = request.args.get('skill', '')
		due = request.args.get('due', '')
		result = save_task(authorization, action, task_id, title, skill, due)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


# POST: a long text payload.
@blueprint.route('/api/tasks/setting', methods=['POST'])
@cross_origin()
def SaveSetting():
	try:
		authorization = request.headers.get('Authorization', '')
		name = request.form.get('name', '')
		value = request.form.get('value', '')
		result = save_setting(authorization, name, value)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/tasks/usual', methods=['GET'])
@cross_origin()
def SaveUsual():
	try:
		authorization = request.headers.get('Authorization', '')
		user_id = request.args.get('userId', '')
		on = request.args.get('on', '')
		result = save_usual(authorization, user_id, on)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
