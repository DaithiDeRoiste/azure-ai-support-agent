import json
import os
import azure.functions as func
import requests
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@app.route(route="smoketest", methods=["GET"])
def smoketest(req: func.HttpRequest) -> func.HttpResponse:
    result = {}
    cred = DefaultAzureCredential()

    # 1. Key Vault via managed identity
    try:
        client = SecretClient(vault_url=os.environ["KEY_VAULT_URL"], credential=cred)
        value = client.get_secret("smoke-test").value
        result["keyvault"] = f"ok (secret length {len(value)})"
    except Exception as e:
        result["keyvault"] = f"error: {type(e).__name__}: {str(e)[:150]}"

    # 2. Graph via managed identity (app permissions)
    try:
        token = cred.get_token("https://graph.microsoft.com/.default").token
        r = requests.get(
            "https://graph.microsoft.com/v1.0/users?$top=1&$select=id",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        result["graph"] = {"status": r.status_code}
        if not r.ok:
            result["graph"]["detail"] = r.text[:150]
    except Exception as e:
        result["graph"] = f"error: {type(e).__name__}: {str(e)[:150]}"

    return func.HttpResponse(json.dumps(result, indent=2), mimetype="application/json")