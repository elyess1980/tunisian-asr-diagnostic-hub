"""Groq calls: strict JSON, limited retries, one fallback model, rate limits."""
import json
import os
import time
from dataclasses import dataclass, field

import groq
from pydantic import BaseModel, ValidationError

INVALID_RETRIES = 2  # extra tries after an invalid answer (accepted criterion)
RATE_WAITS = 3
MAX_WAIT_SECONDS = 60  # a longer wait means a daily limit: stop instead


class AgentError(Exception):
    """This clip failed. Mark it as error."""


class KeyRefused(AgentError):
    """The key is wrong: stop, every other clip would fail too."""


class QuotaExhausted(Exception):
    """Stop the whole run and resume later."""


@dataclass
class Usage:
    calls: int = 0
    tokens: int = 0
    seconds: list[float] = field(default_factory=list)
    models: list[str] = field(default_factory=list)


class LLM:
    def __init__(self, client, primary: str, fallback: str, sleep=time.sleep):
        self.client, self.models, self.sleep = client, [primary, fallback], sleep
        self.usage = Usage()

    @classmethod
    def from_env(cls) -> "LLM":
        key = os.environ.get("GROQ_API_KEY", "")
        if not key.startswith("gsk_"):
            raise AgentError("cle Groq absente ou non remplie dans .env")
        client = groq.Groq(api_key=key, max_retries=0, timeout=30)
        return cls(
            client,
            os.environ.get("GROQ_MODEL_PRIMARY", "openai/gpt-oss-120b"),
            os.environ.get("GROQ_MODEL_FALLBACK", "openai/gpt-oss-20b"),
        )

    def ask(self, system: str, payload: dict, schema: type[BaseModel], check=None):
        for number, model in enumerate(self.models):
            try:
                return self._ask_model(model, system, payload, schema, check)
            except (groq.AuthenticationError, groq.PermissionDeniedError):
                raise KeyRefused("cle Groq refusee") from None
            except QuotaExhausted:
                if number == len(self.models) - 1:
                    raise
            except (groq.APIConnectionError, groq.APIStatusError) as exc:
                if number == len(self.models) - 1:
                    code = getattr(exc, "status_code", "reseau")
                    raise AgentError(f"appel Groq impossible ({code})") from None

    def _ask_model(self, model, system, payload, schema, check):
        invalid = waits = 0
        while True:
            start = time.monotonic()
            try:
                self.usage.calls += 1
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
                    ],
                    response_format={"type": "json_schema", "json_schema": {
                        "name": schema.__name__, "strict": True, "schema": schema.model_json_schema()}},
                    reasoning_effort="low",
                    temperature=0,
                    max_completion_tokens=2000,
                )
            except groq.RateLimitError as exc:
                wait = _retry_after(exc)
                waits += 1
                if "per day" in str(exc) or wait > MAX_WAIT_SECONDS or waits > RATE_WAITS:
                    raise QuotaExhausted("limite Groq atteinte") from None
                self.sleep(wait)
                continue
            self.usage.seconds.append(time.monotonic() - start)
            self.usage.models.append(model)
            if response.usage:
                self.usage.tokens += response.usage.total_tokens
            try:
                answer = schema.model_validate_json(response.choices[0].message.content or "")
                if check:
                    check(answer)
                return answer
            except (ValidationError, ValueError):
                invalid += 1
                if invalid > INVALID_RETRIES:
                    raise AgentError("reponse invalide du modele") from None


def _retry_after(exc) -> float:
    try:
        return float(exc.response.headers.get("retry-after", 10))
    except (AttributeError, ValueError):
        return 10.0
