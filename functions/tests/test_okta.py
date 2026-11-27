"""Okta client: assertion contents, token handling, error mapping, no secret leakage."""
import json

import jwt
import pytest
import requests
from cryptography.hazmat.primitives.asymmetric import rsa

import okta

ORG = "https://example.okta.test"
CLIENT_ID = "0oaTESTCLIENT"
TOKEN = "tok-SECRET-123"


class Resp:
    def __init__(self, status=200, body=None):
        self.status_code = status
        self._body = body
        self.content = b"x" if body is not None else b""

    def json(self):
        if self._body is None:
            raise ValueError("no body")
        return self._body


@pytest.fixture(scope="module")
def keypair():
    private = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    jwk = json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(private))
    jwk["kid"] = "test-kid"
    return private, jwk


@pytest.fixture
def env(monkeypatch, keypair):
    _, jwk = keypair
    monkeypatch.setenv("OKTA_ORG_URL", ORG + "/")
    monkeypatch.setenv("OKTA_CLIENT_ID", CLIENT_ID)
    monkeypatch.setenv("OKTA_PRIVATE_JWK", json.dumps(jwk))
    okta._cache.update(token=None, expires_at=0.0)
    return jwk


class Net:
    """Records calls and plays back responses for token POSTs and API requests."""

    def __init__(self, monkeypatch, token_resp=None, api_resp=None):
        self.token_calls, self.api_calls = [], []
        self.token_resp = token_resp or Resp(200, {"access_token": TOKEN, "expires_in": 3600})
        self.api_resp = api_resp or Resp(200, {})
        monkeypatch.setattr(okta.requests, "post", self._post)
        monkeypatch.setattr(okta.requests, "request", self._request)

    def _post(self, url, data=None, headers=None, timeout=None):
        self.token_calls.append({"url": url, "data": data})
        if isinstance(self.token_resp, Exception):
            raise self.token_resp
        return self.token_resp

    def _request(self, method, url, headers=None, timeout=None):
        self.api_calls.append({"method": method, "url": url, "auth": headers["Authorization"]})
        if isinstance(self.api_resp, Exception):
            raise self.api_resp
        return self.api_resp


def user_body(status="ACTIVE"):
    return {"id": "00uABC", "status": status, "profile": {"login": "alice.fed@davidhomelab.online"}}


# ---- client assertion -------------------------------------------------------

def test_assertion_claims_and_kid(monkeypatch, env, keypair):
    net = Net(monkeypatch)
    okta._token()
    data = net.token_calls[0]["data"]
    public = keypair[0].public_key()
    claims = jwt.decode(data["client_assertion"], public, algorithms=["RS256"], audience=f"{ORG}/oauth2/v1/token")
    assert claims["iss"] == claims["sub"] == CLIENT_ID
    assert claims["exp"] - claims["iat"] <= 300
    assert jwt.get_unverified_header(data["client_assertion"])["kid"] == "test-kid"
    assert data["grant_type"] == "client_credentials"
    assert data["scope"] == "okta.users.read okta.users.manage"
    assert net.token_calls[0]["url"] == f"{ORG}/oauth2/v1/token"


def test_each_assertion_has_unique_jti(monkeypatch, env):
    a = okta._assertion(ORG, CLIENT_ID, env)
    b = okta._assertion(ORG, CLIENT_ID, env)
    ja = jwt.decode(a, options={"verify_signature": False})["jti"]
    jb = jwt.decode(b, options={"verify_signature": False})["jti"]
    assert ja != jb


# ---- token cache ------------------------------------------------------------

def test_token_is_cached(monkeypatch, env):
    net = Net(monkeypatch, api_resp=Resp(200, user_body()))
    okta.get_user("a@b.test")
    okta.get_user("a@b.test")
    assert len(net.token_calls) == 1


def test_token_refreshes_near_expiry(monkeypatch, env):
    net = Net(monkeypatch, api_resp=Resp(200, user_body()))
    okta.get_user("a@b.test")
    okta._cache["expires_at"] = 0  # pretend it expired
    okta.get_user("a@b.test")
    assert len(net.token_calls) == 2


# ---- token failures ---------------------------------------------------------

def test_token_rejected_reports_code_only(monkeypatch, env):
    Net(monkeypatch, token_resp=Resp(401, {"error": "invalid_client", "error_description": "secret detail"}))
    with pytest.raises(okta.OktaError) as e:
        okta.get_user("a@b.test")
    assert "401" in str(e.value) and "invalid_client" in str(e.value)
    assert "secret detail" not in str(e.value)


def test_token_network_failure(monkeypatch, env):
    Net(monkeypatch, token_resp=requests.ConnectionError("boom"))
    with pytest.raises(okta.OktaError):
        okta.get_user("a@b.test")


def test_missing_setting(monkeypatch, env):
    monkeypatch.delenv("OKTA_CLIENT_ID")
    with pytest.raises(okta.OktaError, match="OKTA_CLIENT_ID"):
        okta._token()


def test_bad_key_does_not_leak(monkeypatch, env):
    monkeypatch.setenv("OKTA_PRIVATE_JWK", '{"kty":"RSA","kid":"x","d":"PRIVATEBITS"}')
    with pytest.raises(okta.OktaError) as e:
        okta._token()
    assert "PRIVATEBITS" not in str(e.value)


# ---- get_user ---------------------------------------------------------------

def test_get_user_ok(monkeypatch, env):
    net = Net(monkeypatch, api_resp=Resp(200, user_body("PROVISIONED")))
    u = okta.get_user("alice.fed@davidhomelab.online")
    assert u == {"id": "00uABC", "status": "PROVISIONED", "login": "alice.fed@davidhomelab.online"}
    call = net.api_calls[0]
    assert call["method"] == "GET"
    assert call["url"] == f"{ORG}/api/v1/users/alice.fed@davidhomelab.online"
    assert call["auth"] == f"Bearer {TOKEN}"


def test_get_user_404(monkeypatch, env):
    Net(monkeypatch, api_resp=Resp(404, {"errorCode": "E0000007"}))
    with pytest.raises(okta.OktaNotFound):
        okta.get_user("x@b.test")


@pytest.mark.parametrize("status", [401, 403])
def test_get_user_forbidden(monkeypatch, env, status):
    Net(monkeypatch, api_resp=Resp(status, {"errorCode": "E0000006", "errorSummary": "private words"}))
    with pytest.raises(okta.OktaForbidden) as e:
        okta.get_user("x@b.test")
    assert "private words" not in str(e.value)


def test_get_user_server_error(monkeypatch, env):
    Net(monkeypatch, api_resp=Resp(500, {"errorCode": "E0000009"}))
    with pytest.raises(okta.OktaError):
        okta.get_user("x@b.test")


def test_get_user_network_error(monkeypatch, env):
    Net(monkeypatch, api_resp=requests.Timeout("slow"))
    with pytest.raises(okta.OktaError):
        okta.get_user("x@b.test")


# ---- reset_factors ----------------------------------------------------------

def test_reset_factors_posts_once_to_the_right_path(monkeypatch, env):
    net = Net(monkeypatch, api_resp=Resp(200))
    okta.reset_factors("00uABC")
    assert len(net.api_calls) == 1
    assert net.api_calls[0]["method"] == "POST"
    assert net.api_calls[0]["url"] == f"{ORG}/api/v1/users/00uABC/lifecycle/reset_factors"


def test_reset_factors_forbidden(monkeypatch, env):
    Net(monkeypatch, api_resp=Resp(403, {"errorCode": "E0000006"}))
    with pytest.raises(okta.OktaForbidden):
        okta.reset_factors("00uABC")


def test_reset_factors_failure_is_not_retried(monkeypatch, env):
    net = Net(monkeypatch, api_resp=Resp(500, {"errorCode": "E0000009"}))
    with pytest.raises(okta.OktaError):
        okta.reset_factors("00uABC")
    assert len(net.api_calls) == 1


def test_user_id_is_url_quoted(monkeypatch, env):
    net = Net(monkeypatch, api_resp=Resp(200))
    okta.reset_factors("../../x")
    assert "/api/v1/users/..%2F..%2Fx/lifecycle/reset_factors" in net.api_calls[0]["url"]


def test_access_token_never_in_errors(monkeypatch, env):
    Net(monkeypatch, api_resp=Resp(500, {"errorCode": "E1"}))
    with pytest.raises(okta.OktaError) as e:
        okta.reset_factors("00uABC")
    assert TOKEN not in str(e.value)
