"""Short-lived, audience-specific authorization for trusted local project MCPs."""
import base64
import hashlib
import json
import secrets
import time

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey

from .common import Denied, Principal


def encode(raw):
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def decode(raw):
    return base64.b64decode(raw + "=" * (-len(raw) % 4), altchars=b"-_", validate=True)


def sign(key, audience, actor, body):
    if not isinstance(key, Ed25519PrivateKey):
        raise ValueError("Ed25519 required")
    now = int(time.time())
    data = {"aud": audience, "iat": now, "exp": now + 30, "nonce": secrets.token_hex(24),
            "actor": actor.model_dump() if actor else None, "sha256": hashlib.sha256(body).hexdigest()}
    raw = json.dumps(data, separators=(",", ":")).encode()
    return "Bearer " + encode(raw) + "." + encode(key.sign(raw))


class Verifier:
    def __init__(self, key, audience):
        if not isinstance(key, Ed25519PublicKey):
            raise ValueError("Ed25519 required")
        self.key, self.audience = key, audience
        self.used = {}

    async def __call__(self, request):
        try:
            token = request.headers["authorization"]
            if len(token) > 2048 or not token.startswith("Bearer "):
                raise ValueError()
            encoded, signature = token[7:].split(".")
            raw = decode(encoded)
            self.key.verify(decode(signature), raw)
            data, now = json.loads(raw), int(time.time())
            if (data["aud"] != self.audience or data["iat"] > now + 3 or data["exp"] != data["iat"] + 30
                    or data["exp"] <= now or data["sha256"] != hashlib.sha256(await request.body()).hexdigest()):
                raise ValueError()
            self.used = {k: end for k, end in self.used.items() if end > now}
            if data["nonce"] in self.used or len(self.used) >= 5000:
                raise ValueError()
            self.used[data["nonce"]] = data["exp"]
            return Principal.model_validate(data["actor"]) if data["actor"] else None
        except (KeyError, TypeError, ValueError, InvalidSignature):
            raise Denied(403) from None
