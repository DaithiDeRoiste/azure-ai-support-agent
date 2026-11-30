"""The approver token check: every way it must say yes, and every way it must say no."""
import hashlib
import hmac
import time

import jwt
import pytest
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

import entra_auth
from tokens import CLIENT, KEY, OID, OTHER_KEY, TENANT, bearer, make_token


@pytest.fixture(autouse=True)
def configured(monkeypatch):
    monkeypatch.setenv("ENTRA_TENANT_ID", TENANT)
    monkeypatch.setenv("APPROVER_API_CLIENT_ID", CLIENT)
    monkeypatch.delenv("APPROVER_ROLE", raising=False)
    # Hand back our test public key instead of fetching Microsoft's keys.
    monkeypatch.setattr(entra_auth, "_signing_key", lambda tenant, token: KEY.public_key())


def refused(header, status, code):
    with pytest.raises(entra_auth.AuthError) as e:
        entra_auth.verify(header)
    assert (e.value.status, e.value.code) == (status, code)


def test_valid_token_returns_identity_from_the_token():
    who = entra_auth.verify(bearer())
    assert who.upn == "bob@fixify.test" and who.oid == OID  # normalised to lower case


def test_v1_style_audience_and_issuer_are_accepted():
    who = entra_auth.verify(bearer(aud=f"api://{CLIENT}", iss=f"https://sts.windows.net/{TENANT}/"))
    assert who.oid == OID


def test_upn_claim_is_the_fallback_name():
    who = entra_auth.verify(bearer(preferred_username=None, upn="carol@fixify.test"))
    assert who.upn == "carol@fixify.test"


@pytest.mark.parametrize("header", [None, "", "Bearer", "Bearer ", "Basic abc", "abc", "Bearer a b"])
def test_missing_or_malformed_header(header):
    refused(header, 401, "missing_token")


def test_garbage_and_oversized_tokens():
    refused("Bearer not.a.jwt", 401, "invalid_token")
    refused("Bearer " + "a" * 9000, 401, "invalid_token")


def test_expired_token():
    refused(bearer(exp=int(time.time()) - 3600), 401, "token_expired")


def test_token_not_yet_valid():
    refused(bearer(nbf=int(time.time()) + 3600), 401, "invalid_token")


def test_missing_required_claims():
    for claim in ("exp", "nbf", "iat", "iss", "aud", "sub"):
        refused(bearer(**{claim: None}), 401, "invalid_token")


def test_wrong_audience():
    refused(bearer(aud="99999999-9999-9999-9999-999999999999"), 401, "invalid_token")


def test_wrong_issuer_and_wrong_tenant_claim():
    refused(bearer(iss="https://login.microsoftonline.com/44444444-4444-4444-4444-444444444444/v2.0"), 401, "invalid_token")
    refused(bearer(tid="44444444-4444-4444-4444-444444444444"), 401, "invalid_token")
    refused(bearer(tid=None), 401, "invalid_token")


def test_signature_from_another_key_is_rejected():
    refused("Bearer " + make_token(key=OTHER_KEY), 401, "invalid_token")


def test_tampered_payload_is_rejected():
    head, _, sig = make_token().split(".")
    forged = jwt.utils.base64url_encode(
        b'{"iss":"https://login.microsoftonline.com/%s/v2.0","aud":"%s","tid":"%s","sub":"s","oid":"%s",'
        b'"preferred_username":"evil@x.test","scp":"a","roles":["Approver"],"iat":1,"nbf":1,"exp":9999999999}'
        % (TENANT.encode(), CLIENT.encode(), TENANT.encode(), OID.encode())
    ).decode()
    refused(f"Bearer {head}.{forged}.{sig}", 401, "invalid_token")


def test_alg_none_and_hs256_confusion_are_rejected():
    unsigned = jwt.encode(jwt.decode(make_token(), options={"verify_signature": False}), None, algorithm="none")
    refused("Bearer " + unsigned, 401, "invalid_token")
    pem = KEY.public_key().public_bytes(Encoding.PEM, PublicFormat.SubjectPublicKeyInfo)
    # Hand-built HS256 token "signed" with the public key as the secret (the classic confusion
    # attack), made without PyJWT's own guard so the test works on every version.
    head = jwt.utils.base64url_encode(b'{"alg":"HS256","typ":"JWT"}')
    body = make_token().split(".")[1].encode()
    signing_input = head + b"." + body
    sig = jwt.utils.base64url_encode(hmac.new(pem, signing_input, hashlib.sha256).digest())
    hs = (signing_input + b"." + sig).decode()
    refused("Bearer " + hs, 401, "invalid_token")


def test_user_without_the_approver_role():
    refused(bearer(roles=["Reader"]), 403, "not_an_approver")
    refused(bearer(roles=None), 403, "not_an_approver")
    refused(bearer(roles="Approver"), 403, "not_an_approver")  # a string is not a role list


def test_app_only_token_is_not_a_person():
    refused(bearer(scp=None), 403, "not_a_user_token")


def test_custom_role_name(monkeypatch):
    monkeypatch.setenv("APPROVER_ROLE", "IT.Approver")
    refused(bearer(), 403, "not_an_approver")
    assert entra_auth.verify(bearer(roles=["IT.Approver"])).oid == OID


@pytest.mark.parametrize("oid", [None, "", "not-a-guid"])
def test_identity_claims_must_be_usable(oid):
    refused(bearer(oid=oid), 401, "invalid_token")


def test_no_usable_name():
    refused(bearer(preferred_username=None, upn=None), 401, "invalid_token")


@pytest.mark.parametrize("tenant,client", [("", CLIENT), (TENANT, ""), ("nope", CLIENT), (TENANT, "nope")])
def test_unconfigured_fails_closed_even_with_a_good_token(monkeypatch, tenant, client):
    token = bearer()
    monkeypatch.setenv("ENTRA_TENANT_ID", tenant)
    monkeypatch.setenv("APPROVER_API_CLIENT_ID", client)
    refused(token, 503, "approver_auth_not_configured")


def test_key_fetch_failure_fails_closed(monkeypatch):
    def boom(tenant, token):
        raise OSError("network down")

    monkeypatch.setattr(entra_auth, "_signing_key", boom)
    refused(bearer(), 503, "token_validation_unavailable")


def test_error_codes_never_echo_the_token():
    token = make_token(roles=["Reader"])
    with pytest.raises(entra_auth.AuthError) as e:
        entra_auth.verify("Bearer " + token)
    assert token not in str(e.value) and token not in e.value.code
