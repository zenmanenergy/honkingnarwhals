from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from _Lib.Debugger import Debugger
from Admin.LoginAdmin import login_admin
from Admin.LogoutAdmin import logout_admin

blueprint = Blueprint('Admin', __name__)


# POST, not GET: a password in a URL would be written to the access log.
@blueprint.route('/api/admin/login', methods=['POST'])
@cross_origin()
def LoginAdmin():
	try:
		email = request.form.get('email', '')
		password = request.form.get('password', '')
		result = login_admin(email, password)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/admin/logout', methods=['GET'])
@cross_origin()
def LogoutAdmin():
	try:
		authorization = request.headers.get('Authorization', '')
		result = logout_admin(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
