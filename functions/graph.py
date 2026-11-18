from urllib.parse import quote

import requests
from azure.identity import DefaultAzureCredential
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

GRAPH = "https://graph.microsoft.com/v1.0"
_credential = None
_session = None


def _get_session():
    global _session
    if _session is None:
        s = requests.Session()
        retry = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
            respect_retry_after_header=True,
        )
        s.mount("https://", HTTPAdapter(max_retries=retry))
        _session = s
    return _session


def _headers():
    global _credential
    if _credential is None:
        _credential = DefaultAzureCredential()
    token = _credential.get_token("https://graph.microsoft.com/.default").token
    return {"Authorization": f"Bearer {token}"}


def get_user(upn):
    """Return a minimal user record, or None if the user does not exist."""
    r = _get_session().get(
        f"{GRAPH}/users/{quote(upn, safe='')}",
        params={"$select": "id,displayName,userPrincipalName,accountEnabled,userType,department,jobTitle"},
        headers=_headers(),
        timeout=10,
    )
    if r.status_code == 404:
        return None
    r.raise_for_status()
    return r.json()


def get_user_groups(user_id):
    """Return the display names of the groups the user belongs to (first page only; fine for a small tenant)."""
    r = _get_session().get(
        f"{GRAPH}/users/{user_id}/memberOf/microsoft.graph.group",
        params={"$select": "displayName"},
        headers=_headers(),
        timeout=10,
    )
    r.raise_for_status()
    return [g["displayName"] for g in r.json().get("value", [])]