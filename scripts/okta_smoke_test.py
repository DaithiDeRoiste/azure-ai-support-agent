"""Okta OAuth smoke test (read-only). Never prints tokens or keys.

Run from the repo root with `az login` done:
    python scripts\\okta_smoke_test.py

Proves: (1) private_key_jwt client authentication works, (2) the app can read an
in-scope user, (3) the app cannot read an out-of-scope user (role scoping).
"""
import json, subprocess, sys, time, uuid

import jwt        # pip install "pyjwt[crypto]"
import requests

ORG = "https://integrator-9165388.okta.com"
CLIENT_ID = "0oa1aco3m9n92eb7V698"
SCOPES = "okta.users.read okta.users.manage"
IN_SCOPE = "alice.fed@davidhomelab.online"
OUT_OF_SCOPE = "dave.test@davidhomelab.online"
VAULT, SECRET = "kv-aisupport-mzexo", "okta-private-jwk"


def load_jwk():
    out = subprocess.run(
        ["az", "keyvault", "secret", "show", "--vault-name", VAULT, "--name", SECRET,
         "--query", "value", "-o", "tsv"],
        capture_output=True, text=True, shell=(sys.platform == "win32"),
    )
    if out.returncode != 0:
        sys.exit("Could not read the key from Key Vault: " + out.stderr.strip()[:200])
    return json.loads(out.stdout.strip())


def get_token(jwk):
    key = jwt.algorithms.RSAAlgorithm.from_jwk(json.dumps(jwk))
    now = int(time.time())
    assertion = jwt.encode(
        {"iss": CLIENT_ID, "sub": CLIENT_ID, "aud": f"{ORG}/oauth2/v1/token",
         "iat": now, "exp": now + 300, "jti": str(uuid.uuid4())},
        key, algorithm="RS256", headers={"kid": jwk["kid"]},
    )
    r = requests.post(
        f"{ORG}/oauth2/v1/token",
        data={"grant_type": "client_credentials", "scope": SCOPES,
              "client_assertion_type": "urn:ietf:params:oauth:client-assertion-type:jwt-bearer",
              "client_assertion": assertion},
        headers={"Accept": "application/json"}, timeout=15,
    )
    body = r.json() if r.content else {}
    if r.status_code != 200:
        sys.exit(f"Token request failed: HTTP {r.status_code} "
                 f"{body.get('error')} {body.get('error_description') or body.get('errorSummary')}")
    print(f"token: OK (scopes granted: {body.get('scope')}, expires_in {body.get('expires_in')}s)")
    return body["access_token"]


def read_user(token, login):
    r = requests.get(f"{ORG}/api/v1/users/{login}",
                     headers={"Authorization": f"Bearer {token}", "Accept": "application/json"}, timeout=15)
    body = r.json() if r.content else {}
    if r.status_code == 200:
        return f"HTTP 200 id={body.get('id')} status={body.get('status')}"
    return f"HTTP {r.status_code} {body.get('errorCode')} {body.get('errorSummary')}"


if __name__ == "__main__":
    token = get_token(load_jwk())
    print(f"in-scope     {IN_SCOPE}: {read_user(token, IN_SCOPE)}")
    print(f"out-of-scope {OUT_OF_SCOPE}: {read_user(token, OUT_OF_SCOPE)}")
