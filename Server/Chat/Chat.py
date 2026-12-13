from flask import Blueprint, jsonify, request
from flask_cors import cross_origin

from Chat.Channels import get_channels
from Chat.GetMessages import get_messages
from Chat.Moderate import moderate
from Chat.Photo import get_photo
from Chat.Seen import get_seen
from Chat.SendChat import send_chat
from Chat.Typing import set_typing
from _Lib.Debugger import Debugger

blueprint = Blueprint('Chat', __name__)


@blueprint.route('/api/chat/channels', methods=['GET'])
@cross_origin()
def GetChannels():
	try:
		authorization = request.headers.get('Authorization', '')
		result = get_channels(authorization)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/chat/messages', methods=['GET'])
@cross_origin()
def GetMessages():
	try:
		authorization = request.headers.get('Authorization', '')
		channel = request.args.get('channel', '')
		before = request.args.get('before', '')
		result = get_messages(authorization, channel, before)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


# POST so that what people say stays out of access logs.
@blueprint.route('/api/chat/send', methods=['POST'])
@cross_origin()
def SendChat():
	try:
		authorization = request.headers.get('Authorization', '')
		channel = request.form.get('channel', '')
		text = request.form.get('text', '')
		image = request.form.get('image', '')
		width = request.form.get('width', '')
		height = request.form.get('height', '')
		result = send_chat(authorization, channel, text, image, width, height)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/chat/typing', methods=['GET'])
@cross_origin()
def SetTyping():
	try:
		authorization = request.headers.get('Authorization', '')
		channel = request.args.get('channel', '')
		result = set_typing(authorization, channel)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/chat/photo', methods=['GET'])
@cross_origin()
def GetPhoto():
	try:
		authorization = request.headers.get('Authorization', '')
		message_id = request.args.get('id', '')
		result = get_photo(authorization, message_id)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/chat/moderate', methods=['GET'])
@cross_origin()
def Moderate():
	try:
		authorization = request.headers.get('Authorization', '')
		message_id = request.args.get('id', '')
		action = request.args.get('action', '')
		result = moderate(authorization, message_id, action)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)


@blueprint.route('/api/chat/seen', methods=['GET'])
@cross_origin()
def GetSeen():
	try:
		authorization = request.headers.get('Authorization', '')
		channel = request.args.get('channel', '')
		result = get_seen(authorization, channel)
		return jsonify(result)
	except Exception as e:
		return Debugger(e)
