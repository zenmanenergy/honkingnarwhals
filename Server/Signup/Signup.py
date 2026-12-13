from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from Signup.Decide import approve_signup, reject_signup
from Signup.DecideFamily import approve_family, reject_family
from Signup.GetSignups import get_signups
from Signup.PasswordLink import make_link, set_password
from _Lib.Debugger import Debugger

blueprint = Blueprint('Signup', __name__)


@blueprint.route('/api/signups', methods=['GET'])
@cross_origin()
def GetSignups():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_signups(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/signups/approve', methods=['GET'])
@cross_origin()
def ApproveSignup():
	try:
		authorization = request.headers.get('Authorization', '')
		signup_id = request.args.get('id', '')
		result = approve_signup(authorization, signup_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/signups/reject', methods=['GET'])
@cross_origin()
def RejectSignup():
	try:
		authorization = request.headers.get('Authorization', '')
		signup_id = request.args.get('id', '')
		result = reject_signup(authorization, signup_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/signups/link', methods=['GET'])
@cross_origin()
def MakeLink():
	try:
		authorization = request.headers.get('Authorization', '')
		user_id = request.args.get('userId', '')
		result = make_link(authorization, user_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/signups/family/approve', methods=['GET'])
@cross_origin()
def ApproveFamily():
	try:
		authorization = request.headers.get('Authorization', '')
		request_id = request.args.get('id', '')
		result = approve_family(authorization, request_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/signups/family/reject', methods=['GET'])
@cross_origin()
def RejectFamily():
	try:
		authorization = request.headers.get('Authorization', '')
		request_id = request.args.get('id', '')
		result = reject_family(authorization, request_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


# POST, not GET: the token and password must stay out of access logs.
@blueprint.route('/api/welcome', methods=['POST'])
@cross_origin()
def SetPassword():
	try:
		token = request.form.get('token', '')
		password = request.form.get('password', '')
		result = set_password(token, password)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
