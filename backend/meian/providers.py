import json
import os
from urllib.error import URLError
from urllib.request import Request, urlopen


class ProviderError(Exception):
    pass


def post_json(url, key, payload, max_bytes=8_000_000):
    try:
        request = Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=20) as response:
            raw = response.read(max_bytes + 1)
        if len(raw) > max_bytes:
            raise ProviderError("Provider response exceeds the size limit")
        return json.loads(raw)
    except (URLError, OSError, ValueError) as exc:
        raise ProviderError("Provider request failed") from exc


def llm_configured():
    return all(os.environ.get(key) for key in ("LLM_API_KEY", "LLM_BASE_URL", "LLM_MODEL"))


def generate(system, history, question):
    response = post_json(
        os.environ["LLM_BASE_URL"].rstrip("/") + "/chat/completions",
        os.environ["LLM_API_KEY"],
        {
            "model": os.environ["LLM_MODEL"],
            "temperature": 0.2,
            "max_tokens": 600,
            "messages": [{"role": "system", "content": system}, *history, {"role": "user", "content": question}],
        },
    )
    try:
        answer = response["choices"][0]["message"]["content"].strip()
        if not answer:
            raise ValueError("Empty completion")
        return answer
    except (AttributeError, IndexError, KeyError, TypeError, ValueError) as exc:
        raise ProviderError("Invalid completion response") from exc


def synthesize(text, character):
    voice = character.get("voice_id") or os.getenv("MINIMAX_VOICE_ID")
    url, key, model = [os.getenv(f"MINIMAX_{name}") for name in ("BASE_URL", "API_KEY", "MODEL")]
    if not all((url, key, model, voice)):
        return None
    response = post_json(
        url,
        key,
        {
            "model": model,
            "text": text,
            "stream": False,
            "output_format": "hex",
            "voice_setting": {"voice_id": voice},
            "audio_setting": {"format": "mp3", "sample_rate": 32000, "channel": 1},
        },
    )
    try:
        if response["base_resp"]["status_code"] != 0:
            raise ValueError("TTS rejected")
        audio = bytes.fromhex(response["data"]["audio"])
        if not audio:
            raise ValueError("Empty audio")
        return audio
    except (KeyError, TypeError, ValueError) as exc:
        raise ProviderError("Invalid synthesis response") from exc
