from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from Profile.ChangePassword import change_password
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


# POST, not GET: phone numbers and passwords stay out of access logs.
@blueprint.route('/api/profile/save', methods=['POST'])
@cross_origin()
def SaveProfile():
	try:
		authorization = request.headers.get('Authorization', '')
		phone = request.form.get('phone', '')
		school = request.form.get('school', '')
		result = save_profile(authorization, phone, school)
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
