# vanaras/llm/llm_client.py
import requests
import json
from vanaras.config import LLM_URL, LLM_MODEL


def ask_llm(messages, tools=None, stream=False):
    """
    Generic LLM wrapper for Ollama with tool-calling support for Llama 3.1.
    If stream=True, returns a generator yielding chunks of content.
    """

    payload = {
        "model": LLM_MODEL,
        "messages": messages,
        "stream": stream,
    }

    if tools:
        payload["tools"] = tools

    try:
        r = requests.post(LLM_URL, json=payload, timeout=300, stream=stream)
        r.raise_for_status()
    except Exception as e:
        return {"error": f"LLM request failed: {e}"}

    if stream:
        return r.iter_lines()

    try:
        data = r.json()
    except Exception:
        return {"error": f"Invalid JSON from LLM. Raw response: {r.text[:200]}..."}

    return data
