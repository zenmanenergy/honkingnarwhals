from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from Review.ApplySuggestion import apply_suggestion
from Review.GetReview import get_review
from Review.StartReview import start_review
from _Lib.Debugger import Debugger

blueprint = Blueprint('Review', __name__)


@blueprint.route('/api/review', methods=['GET'])
@cross_origin()
def GetReview():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_review(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/review/start', methods=['GET'])
@cross_origin()
def StartReview():
	try:
		authorization = request.headers.get('Authorization', '')
		result = start_review(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/review/apply', methods=['GET'])
@cross_origin()
def ApplySuggestion():
	try:
		authorization = request.headers.get('Authorization', '')
		suggestion_id = request.args.get('id', '')
		decision = request.args.get('decision', '')
		result = apply_suggestion(authorization, suggestion_id, decision)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
