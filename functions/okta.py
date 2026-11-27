"""Minimal Okta client: OAuth 2.0 service app with private_key_jwt, two operations.

Config (app settings, none of them a secret except the key, which is a Key Vault reference):
    OKTA_ORG_URL       https://<org>.okta.com
    OKTA_CLIENT_ID     the API Services app's client ID
    OKTA_PRIVATE_JWK   the private key as a JWK JSON string

The app's admin role is scoped to one Okta group, so Okta itself answers 403 for anyone
outside it. This module never logs tokens, keys or response bodies.
"""
import json
import os
import threading
import time
import uuid

import jwt
import requests

SCOPES = "okta.users.read okta.users.manage"
TIMEOUT = 15
_TOKEN_MARGIN = 60  # refresh a minute before expiry

_lock = threading.Lock()
_cache = {"token": None, "expires_at": 0.0}


class OktaError(Exception):
    """Any failure talking to Okta. Messages carry status and error code only."""


class OktaNotFound(OktaError):
    pass


class OktaForbidden(OktaError):
    """Okta refused: the user is outside the app's scoped role, or the scope is missing."""


def _cfg(name):
    value = os.environ.get(name)
    if not value:
        raise OktaError(f"Missing setting {name}")
    return value


def _org():
    return _cfg("OKTA_ORG_URL").rstrip("/")


def _assertion(org, client_id, jwk):
    now = int(time.time())
    key = jwt.algorithms.RSAAlgorithm.from_jwk(json.dumps(jwk))
    return jwt.encode(
        {"iss": client_id, "sub": client_id, "aud": f"{org}/oauth2/v1/token",
         "iat": now, "exp": now + 300, "jti": str(uuid.uuid4())},
        key, algorithm="RS256", headers={"kid": jwk["kid"]},
    )


def _token():
    with _lock:
        if _cache["token"] and time.time() < _cache["expires_at"] - _TOKEN_MARGIN:
            return _cache["token"]
        org, client_id = _org(), _cfg("OKTA_CLIENT_ID")
        try:
            jwk = json.loads(_cfg("OKTA_PRIVATE_JWK"))
            assertion = _assertion(org, client_id, jwk)
        except OktaError:
            raise
        except Exception as e:
            raise OktaError(f"Could not build client assertion ({type(e).__name__})") from None
        try:
            r = requests.post(
                f"{org}/oauth2/v1/token",
                data={"grant_type": "client_credentials", "scope": SCOPES,
                      "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
                      "client_assertion": assertion},
                headers={"Accept": "application/json"}, timeout=TIMEOUT,
            )
        except requests.RequestException as e:
            raise OktaError(f"Token request failed ({type(e).__name__})") from None
        if r.status_code != 200:
            raise OktaError(f"Token request rejected: HTTP {r.status_code} {_error_code(r)}")
        body = r.json()
        _cache["token"] = body["access_token"]
        _cache["expires_at"] = time.time() + int(body.get("expires_in", 3600))
        return _cache["token"]


def _error_code(r):
    try:
        b = r.json()
        return b.get("error") or b.get("errorCode") or ""
    except Exception:
        return ""


def _call(method, path):
    try:
        r = requests.request(
            method, f"{_org()}{path}",
            headers={"Authorization": f"Bearer {_token()}", "Accept": "application/json"},
            timeout=TIMEOUT,
        )
    except requests.RequestException as e:
        raise OktaError(f"Okta request failed ({type(e).__name__})") from None
    if r.status_code == 404:
        raise OktaNotFound("User not found in Okta")
    if r.status_code in (401, 403):
        raise OktaForbidden(f"Okta refused the request: HTTP {r.status_code} {_error_code(r)}")
    if r.status_code >= 300:
        raise OktaError(f"Okta returned HTTP {r.status_code} {_error_code(r)}")
    return r


def get_user(login):
    """Return {"id", "status", "login"}. Raises OktaNotFound / OktaForbidden / OktaError."""
    body = _call("GET", f"/api/v1/users/{requests.utils.quote(login, safe='@')}").json()
    return {"id": body["id"], "status": body.get("status"), "login": (body.get("profile") or {}).get("login")}


def reset_factors(user_id):
    """Reset all MFA factors for one verified Okta user ID. A write: callers must not retry blindly."""
    _call("POST", f"/api/v1/users/{requests.utils.quote(user_id, safe='')}/lifecycle/reset_factors")
