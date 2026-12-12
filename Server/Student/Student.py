from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from _Lib.Debugger import Debugger
from Student.SaveStudent import save_student

blueprint = Blueprint('Student', __name__)


# POST, not GET: these are students' names and contact details, which must stay out of access logs.
@blueprint.route('/api/students/signup', methods=['POST'])
@cross_origin()
def SaveStudent():
	try:
		data = request.form.to_dict()
		result = save_student(data)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
