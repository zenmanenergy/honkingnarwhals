import uuid


def NewUUID(prefix):
	"""3-letter entity prefix followed by 32 hex characters."""
	return prefix + uuid.uuid4().hex
