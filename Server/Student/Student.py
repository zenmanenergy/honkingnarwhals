from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from _Lib.Debugger import Debugger
from Signup.SaveSignup import save_signup

blueprint = Blueprint('Student', __name__)


# Mentors sign up here too.
# POST, not GET: these are students' names and contact details, which must stay out of access logs.
@blueprint.route('/api/students/signup', methods=['POST'])
@cross_origin()
def SaveStudent():
	try:
		data = request.form.to_dict()
		result = save_signup(data)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
