import json

from dotenv import load_dotenv
import os

load_dotenv(".env", override=True)


OPENAI_API_TOKEN = os.getenv("OPENAI_API_TOKEN", "")
DEEPSEEK_API_TOKEN = os.getenv("DEEPSEEK_API_TOKEN", "")
ANTHROPIC_API_TOKEN = os.getenv("ANTHROPIC_API_TOKEN", "")
OPENROUTER_API_TOKEN = os.getenv("OPENROUTER_API_TOKEN", "")
AGENTPLATFORM_API_TOKEN = os.getenv("AGENTPLATFORM_API_TOKEN", "")
YANDEX_API_TOKEN = os.getenv("YANDEX_API_TOKEN", "")
YANDEX_FOLDER_ID = os.getenv("YANDEX_FOLDER_ID", "")

http_proxy_str = os.getenv("PROXY_LIST")
HTTP_PROXY = json.loads(http_proxy_str) if http_proxy_str else []

CRM_PASSWORD = os.getenv("CRM_PASSWORD", "")
CRM_USERNAME = os.getenv("CRM_USERNAME", "")
CRM_LOGIN_URL = os.getenv("CRM_LOGIN_URL", "")
CRM_CREATE_URL = os.getenv("CRM_CREATE_URL", "")
