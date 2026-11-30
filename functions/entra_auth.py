"""Who is the approver? Prove it with an Entra ID access token instead of trusting a name.

The caller sends `Authorization: Bearer <access token>` for the "AI Support Approver API" app
registration. This module checks, in this order, and fails closed on anything unexpected:

  1. The signature, against Microsoft's published keys for OUR tenant (RS256 only).
  2. Expiry and not-before.
  3. Audience is this API; issuer and `tid` are our tenant.
  4. It is a signed-in person (has `scp`), not an app-only token.
  5. The `roles` claim contains the approver app role (default "Approver").

The identity comes from the token (`preferred_username`, `oid`), never from the request body.
Tokens, claims beyond those two, and key material are never logged or returned.

Config (app settings): ENTRA_TENANT_ID, APPROVER_API_CLIENT_ID, APPROVER_ROLE (default Approver).
"""
import logging
import os
import re
from dataclasses import dataclass

import jwt
from jwt import PyJWKClient

DEFAULT_ROLE = "Approver"
GUID = re.compile(r"^[0-9a-fA-F]{8}-([0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$")
MAX_TOKEN_BYTES = 8192
CLOCK_SKEW_SECONDS = 60

_jwks = {}


class AuthError(Exception):
    """`status` is the HTTP code to return, `code` a stable value that is safe to show a caller."""

    def __init__(self, status, code):
        super().__init__(code)
        self.status, self.code = status, code


@dataclass(frozen=True)
class Identity:
    upn: str
    oid: str


def _config():
    tenant = os.environ.get("ENTRA_TENANT_ID", "").strip()
    client = os.environ.get("APPROVER_API_CLIENT_ID", "").strip()
    role = os.environ.get("APPROVER_ROLE", DEFAULT_ROLE).strip() or DEFAULT_ROLE
    if not GUID.match(tenant) or not GUID.match(client):
        # Misconfiguration must never turn into "anyone may approve".
        raise AuthError(503, "approver_auth_not_configured")
    return tenant.lower(), client.lower(), role


def _signing_key(tenant, token):
    client = _jwks.get(tenant)
    if client is None:
        client = _jwks[tenant] = PyJWKClient(
            f"https://login.microsoftonline.com/{tenant}/discovery/v2.0/keys", cache_keys=True
        )
    return client.get_signing_key_from_jwt(token).key


def _bearer(header):
    parts = (header or "").split(" ")
    if len(parts) != 2 or parts[0].lower() != "bearer" or not parts[1]:
        raise AuthError(401, "missing_token")
    if len(parts[1]) > MAX_TOKEN_BYTES:
        raise AuthError(401, "invalid_token")
    return parts[1]


def verify(authorization_header):
    """Return the approver's Identity or raise AuthError."""
    tenant, client, role = _config()
    token = _bearer(authorization_header)

    try:
        key = _signing_key(tenant, token)
        claims = jwt.decode(
            token,
            key,
            algorithms=["RS256"],  # never read the algorithm from the token header
            audience=[client, f"api://{client}"],
            leeway=CLOCK_SKEW_SECONDS,
            options={"require": ["exp", "nbf", "iat", "iss", "aud", "sub"], "verify_iss": False},
        )
    except jwt.ExpiredSignatureError:
        raise AuthError(401, "token_expired") from None
    except jwt.PyJWTError:
        raise AuthError(401, "invalid_token") from None
    except Exception:
        # Key fetch/network trouble: refuse, and say so without leaking detail.
        logging.exception("Could not validate approver token")
        raise AuthError(503, "token_validation_unavailable") from None

    allowed_issuers = {f"https://login.microsoftonline.com/{tenant}/v2.0", f"https://sts.windows.net/{tenant}/"}
    if claims.get("iss") not in allowed_issuers or str(claims.get("tid", "")).lower() != tenant:
        raise AuthError(401, "invalid_token")
    if not claims.get("scp"):
        raise AuthError(403, "not_a_user_token")  # app-only tokens carry roles but no scp
    roles = claims.get("roles")
    if not isinstance(roles, list) or role not in roles:
        raise AuthError(403, "not_an_approver")

    oid = str(claims.get("oid", "")).strip().lower()
    upn = str(claims.get("preferred_username") or claims.get("upn") or "").strip().lower()
    if not GUID.match(oid) or not upn or len(upn) > 100:
        raise AuthError(401, "invalid_token")
    return Identity(upn=upn, oid=oid)
