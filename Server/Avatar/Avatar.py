from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from Avatar.DeleteAvatar import delete_avatar
from Avatar.GetAvatars import get_all_avatars, get_avatars
from Avatar.SaveAvatar import save_avatar
from _Lib.Debugger import Debugger

blueprint = Blueprint('Avatar', __name__)


@blueprint.route('/api/avatars', methods=['GET'])
@cross_origin()
def GetAvatars():
	try:
		authorization = request.headers.get('Authorization', '')
		ids = request.args.get('ids', '')
		result = get_avatars(authorization, ids)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/avatars/all', methods=['GET'])
@cross_origin()
def GetAllAvatars():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_all_avatars(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


# POST: a picture does not fit in an address.
@blueprint.route('/api/avatars/save', methods=['POST'])
@cross_origin()
def SaveAvatar():
	try:
		authorization = request.headers.get('Authorization', '')
		image = request.form.get('image', '')
		result = save_avatar(authorization, image)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/avatars/delete', methods=['GET'])
@cross_origin()
def DeleteAvatar():
	try:
		authorization = request.headers.get('Authorization', '')
		user_id = request.args.get('userId', '')
		result = delete_avatar(authorization, user_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
