from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from _Lib.Debugger import Debugger
from Idea.GetIdeas import get_idea, get_ideas
from Idea.ReviewIdea import review_idea
from Idea.SendMessage import send_message

blueprint = Blueprint('Idea', __name__)


@blueprint.route('/api/ideas', methods=['GET'])
@cross_origin()
def GetIdeas():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_ideas(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/ideas/<string:id>', methods=['GET'])
@cross_origin()
def GetIdea(id):
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_idea(authorization, id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


# POST: can be a long text payload.
@blueprint.route('/api/ideas/message', methods=['POST'])
@cross_origin()
def SendMessage():
	try:
		authorization = request.headers.get('Authorization', '')
		idea_id = request.form.get('id', '')
		text = request.form.get('text', '')
		result = send_message(authorization, idea_id, text)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/ideas/review', methods=['GET'])
@cross_origin()
def ReviewIdea():
	try:
		authorization = request.headers.get('Authorization', '')
		idea_id = request.args.get('id', '')
		decision = request.args.get('decision', '')
		skip = request.args.get('skip', '')
		result = review_idea(authorization, idea_id, decision, skip)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
