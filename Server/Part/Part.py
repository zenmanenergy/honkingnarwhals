from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from Part.GetParts import get_parts
from Part.SavePart import save_part
from _Lib.Debugger import Debugger

blueprint = Blueprint('Part', __name__)


@blueprint.route('/api/parts', methods=['GET'])
@cross_origin()
def GetParts():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_parts(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/parts/save', methods=['GET'])
@cross_origin()
def SavePart():
	try:
		authorization = request.headers.get('Authorization', '')
		action = request.args.get('action', '')
		part_id = request.args.get('id', '')
		name = request.args.get('name', '')
		quantity = request.args.get('quantity', '1')
		reason = request.args.get('reason', '')
		task_id = request.args.get('taskId', '')
		result = save_part(authorization, action, part_id, name, quantity, reason, task_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
