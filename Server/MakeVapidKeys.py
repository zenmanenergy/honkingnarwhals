"""Run once: prints the two lines to paste into Server/.env. Changing the keys later turns everyone's notifications off."""
import base64

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ec


def text(data):
	return base64.urlsafe_b64encode(data).rstrip(b'=').decode()


key = ec.generate_private_key(ec.SECP256R1())
print('VAPID_PRIVATE_KEY=' + text(key.private_numbers().private_value.to_bytes(32, 'big')))
print('VAPID_PUBLIC_KEY=' + text(key.public_key().public_bytes(serialization.Encoding.X962, serialization.PublicFormat.UncompressedPoint)))
