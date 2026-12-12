from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from _Lib.Debugger import Debugger
from Dashboard.GetDashboard import get_dashboard

blueprint = Blueprint('Dashboard', __name__)


@blueprint.route('/api/dashboard', methods=['GET'])
@cross_origin()
def GetDashboard():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_dashboard(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
