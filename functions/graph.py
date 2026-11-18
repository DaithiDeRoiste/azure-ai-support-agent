from urllib.parse import quote

import requests
from azure.identity import DefaultAzureCredential

GRAPH = "https://graph.microsoft.com/v1.0"
_credential = None


def _headers():
    global _credential
    if _credential is None:
        _credential = DefaultAzureCredential()
    token = _credential.get_token("https://graph.microsoft.com/.default").token
    return {"Authorization": f"Bearer {token}"}


def get_user(upn):
    """Return a minimal user record, or None if the user does not exist."""
    r = requests.get(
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
    r = requests.get(
        f"{GRAPH}/users/{user_id}/memberOf/microsoft.graph.group",
        params={"$select": "displayName"},
        headers=_headers(),
        timeout=10,
    )
    r.raise_for_status()
    return [g["displayName"] for g in r.json().get("value", [])]