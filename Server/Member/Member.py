from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from _Lib.Debugger import Debugger
from Admin.LogoutAdmin import logout_admin as end_session
from Member.GetMember import get_me
from Member.SendLink import send_link
from Member.SignIn import sign_in

blueprint = Blueprint('Member', __name__)


# POST so that email addresses and codes stay out of access logs.
@blueprint.route('/api/member/link', methods=['POST'])
@cross_origin()
def SendLink():
	try:
		email = request.form.get('email', '')
		result = send_link(email)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/member/signin', methods=['POST'])
@cross_origin()
def SignIn():
	try:
		email = request.form.get('email', '')
		code = request.form.get('code', '')
		result = sign_in(email, code)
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


@blueprint.route('/api/member/logout', methods=['GET'])
@cross_origin()
def LogoutMember():
	try:
		authorization = request.headers.get('Authorization', '')
		result = end_session(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
