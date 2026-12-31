import os

from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version=os.environ.get("OPENAI_API_VERSION", "2024-06-01"),
)
DEPLOYMENT = os.environ["AZURE_OPENAI_CHAT_DEPLOYMENT"]


def chat(system: str, user: str, timeout: float | None = None) -> str:
    """`timeout` (seconds) is a hard limit: no retries. Default: the SDK's own."""
    api = client.with_options(timeout=timeout, max_retries=0) if timeout else client
    response = api.chat.completions.create(
        model=DEPLOYMENT,
        temperature=0,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
    )
    return response.choices[0].message.content