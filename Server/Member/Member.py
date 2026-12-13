from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from _Lib.Debugger import Debugger
from Admin.LogoutAdmin import logout_admin as end_session
from Member.GetMember import get_me
from Member.SignIn import sign_in
from Member.SwitchView import switch_view

blueprint = Blueprint('Member', __name__)


# POST so that passwords stay out of access logs.
@blueprint.route('/api/member/signin', methods=['POST'])
@cross_origin()
def SignIn():
	try:
		email = request.form.get('email', '')
		password = request.form.get('password', '')
		new_password = request.form.get('newPassword', '')
		result = sign_in(email, password, new_password)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/member/me', methods=['GET'])
@cross_origin()
def GetMe():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_me(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/member/view', methods=['GET'])
@cross_origin()
def SwitchView():
	try:
		authorization = request.headers.get('Authorization', '')
		view = request.args.get('view', '')
		result = switch_view(authorization, view)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/member/logout', methods=['GET'])
@cross_origin()
def LogoutMember():
	try:
		authorization = request.headers.get('Authorization', '')
		result = end_session(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
