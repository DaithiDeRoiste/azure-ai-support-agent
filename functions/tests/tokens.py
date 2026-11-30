"""Build Entra-style access tokens signed with a throwaway key, so no test touches Microsoft."""
import time

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

TENANT = "11111111-1111-1111-1111-111111111111"
CLIENT = "22222222-2222-2222-2222-222222222222"
OID = "33333333-3333-3333-3333-333333333333"

KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
OTHER_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def claims(**overrides):
    now = int(time.time())
    base = {
        "iss": f"https://login.microsoftonline.com/{TENANT}/v2.0",
        "aud": CLIENT,
        "tid": TENANT,
        "sub": "subject",
        "oid": OID,
        "preferred_username": "Bob@Fixify.test",
        "scp": "Approvals.Decide",
        "roles": ["Approver"],
        "iat": now,
        "nbf": now,
        "exp": now + 3600,
    }
    base.update(overrides)
    return {k: v for k, v in base.items() if v is not None}


def make_token(key=KEY, alg="RS256", **overrides):
    return jwt.encode(claims(**overrides), key, algorithm=alg)


def bearer(**overrides):
    return f"Bearer {make_token(**overrides)}"
