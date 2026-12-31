import os
import time
from dataclasses import dataclass

from dotenv import load_dotenv
from openai import AzureOpenAI

load_dotenv()

client = AzureOpenAI(
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version=os.environ.get("OPENAI_API_VERSION", "2024-06-01"),
)
DEPLOYMENT = os.environ["AZURE_OPENAI_CHAT_DEPLOYMENT"]


class ChatError(Exception):
    """A chat call that failed or timed out. The original error is its __cause__."""

    def __init__(self, cause: Exception, latency_ms: int):
        super().__init__(f"{type(cause).__name__}: {cause}")
        self.model, self.latency_ms = DEPLOYMENT, latency_ms
        # Azure's own safety filter refused the prompt (a jailbreak attempt, for example).
        self.filtered = (getattr(cause, "code", None) == "content_filter"
                         or "content management policy" in str(cause))


@dataclass
class Reply:
    """What one chat call returned, and what it used."""
    text: str
    model: str
    tokens_in: int
    tokens_out: int
    latency_ms: int


def chat(system: str, user: str, timeout: float | None = None, max_tokens: int = 800) -> Reply:
    """`timeout` (seconds) is a hard limit: no retries. Default: the SDK's own."""
    api = client.with_options(timeout=timeout, max_retries=0) if timeout else client
    started = time.perf_counter()
    try:
        response = api.chat.completions.create(
            model=DEPLOYMENT,
            temperature=0,
            max_tokens=max_tokens,  # the most one call can cost
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        )
    except Exception as e:
        raise ChatError(e, round((time.perf_counter() - started) * 1000)) from e
    usage = response.usage
    return Reply(
        text=response.choices[0].message.content,
        model=response.model or DEPLOYMENT,
        tokens_in=usage.prompt_tokens if usage else 0,
        tokens_out=usage.completion_tokens if usage else 0,
        latency_ms=round((time.perf_counter() - started) * 1000),
    )
