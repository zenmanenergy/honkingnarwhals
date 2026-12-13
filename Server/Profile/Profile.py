from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from Profile.ChangePassword import change_password
from Profile.FamilyRequest import cancel_request, request_parent, request_removal
from Profile.GetProfile import get_profile
from Profile.SaveProfile import save_profile
from _Lib.Debugger import Debugger

blueprint = Blueprint('Profile', __name__)


@blueprint.route('/api/profile', methods=['GET'])
@cross_origin()
def GetProfile():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_profile(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


# POST, not GET: personal details and passwords stay out of access logs.
@blueprint.route('/api/profile/save', methods=['POST'])
@cross_origin()
def SaveProfile():
	try:
		authorization = request.headers.get('Authorization', '')
		data = request.form.to_dict()
		result = save_profile(authorization, data)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/profile/parent', methods=['POST'])
@cross_origin()
def RequestParent():
	try:
		authorization = request.headers.get('Authorization', '')
		first = request.form.get('firstName', '')
		last = request.form.get('lastName', '')
		email = request.form.get('email', '')
		phone = request.form.get('phone', '')
		result = request_parent(authorization, first, last, email, phone)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/profile/parent/remove', methods=['GET'])
@cross_origin()
def RequestRemoval():
	try:
		authorization = request.headers.get('Authorization', '')
		parent_id = request.args.get('parentId', '')
		result = request_removal(authorization, parent_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/profile/parent/cancel', methods=['GET'])
@cross_origin()
def CancelRequest():
	try:
		authorization = request.headers.get('Authorization', '')
		request_id = request.args.get('id', '')
		result = cancel_request(authorization, request_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/profile/password', methods=['POST'])
@cross_origin()
def ChangePassword():
	try:
		authorization = request.headers.get('Authorization', '')
		current = request.form.get('current', '')
		new_password = request.form.get('password', '')
		result = change_password(authorization, current, new_password)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
