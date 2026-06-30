from config import CRM_PASSWORD, CRM_USERNAME, CRM_LOGIN_URL, CRM_CREATE_URL
import httpx

_client: httpx.AsyncClient | None = None
_auth_token: str | None = None


def get_client() -> httpx.AsyncClient:
    global _client
    if _client is None:
        _client = httpx.AsyncClient(timeout=2000)
    return _client


async def login():
    global _auth_token
    client = get_client()

    response = await client.post(
        CRM_LOGIN_URL, data={"username": CRM_USERNAME, "password": CRM_PASSWORD}
    )

    if response.status_code != 200:
        raise Exception(f"Ошибка авторизации: {response.text}")

    token = response.json().get("access_token")
    if not token:
        raise Exception("В ответе нет access_token")

    _auth_token = token


async def get_auth_headers() -> dict:
    if not _auth_token:
        await login()
    return {"Authorization": f"Bearer {_auth_token}"}


async def create_item_crm(data: list) -> dict:
    client = get_client()
    headers = await get_auth_headers()

    response = await client.post(CRM_CREATE_URL, headers=headers, json=data)
    response.raise_for_status()

    return response.json()
