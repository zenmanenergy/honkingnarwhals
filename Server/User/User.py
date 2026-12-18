from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from _Lib.Debugger import Debugger
from User.DeleteUser import delete_user
from User.GetUser import get_user
from User.GetUsers import get_users
from User.LinkUsers import link_users, unlink_users
from User.ResetPassword import reset_password
from User.SaveUser import save_user

blueprint = Blueprint('User', __name__)


@blueprint.route('/api/users', methods=['GET'])
@cross_origin()
def GetUsers():
	try:
		authorization = request.headers.get('Authorization', '')
		search = request.args.get('search', '')
		role = request.args.get('role', '')
		limit = request.args.get('limit', 50, type=int)
		offset = request.args.get('offset', 0, type=int)
		result = get_users(authorization, search=search, role=role, limit=limit, offset=offset)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/users/<string:id>', methods=['GET'])
@cross_origin()
def GetUser(id):
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_user(authorization, id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


# POST, not GET: carries personal details and sometimes a password.
@blueprint.route('/api/users/save', methods=['POST'])
@cross_origin()
def SaveUser():
	try:
		authorization = request.headers.get('Authorization', '')
		data = request.form.to_dict()
		result = save_user(authorization, data)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/users/delete', methods=['GET'])
@cross_origin()
def DeleteUser():
	try:
		authorization = request.headers.get('Authorization', '')
		user_id = request.args.get('id', '')
		result = delete_user(authorization, user_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/users/reset-password', methods=['GET'])
@cross_origin()
def ResetPassword():
	try:
		authorization = request.headers.get('Authorization', '')
		user_id = request.args.get('id', '')
		result = reset_password(authorization, user_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/users/link', methods=['GET'])
@cross_origin()
def LinkUsers():
	try:
		authorization = request.headers.get('Authorization', '')
		parent_id = request.args.get('parentId', '')
		student_id = request.args.get('studentId', '')
		result = link_users(authorization, parent_id, student_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/users/unlink', methods=['GET'])
@cross_origin()
def UnlinkUsers():
	try:
		authorization = request.headers.get('Authorization', '')
		parent_id = request.args.get('parentId', '')
		student_id = request.args.get('studentId', '')
		result = unlink_users(authorization, parent_id, student_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
