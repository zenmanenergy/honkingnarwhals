import logging

from flask import jsonify

logger = logging.getLogger('honkingnarwhals')


def Debugger(error):
	"""Logs the full error on the server and returns a safe message to the browser."""
	logger.error('Request failed', exc_info=error)
	return jsonify({'success': False, 'message': 'Something went wrong on the server.'}), 500
