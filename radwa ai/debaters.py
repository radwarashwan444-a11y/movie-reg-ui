"""A Debater wraps one free LLM provider behind a common interface."""
import os
from dataclasses import dataclass

from openai import OpenAI

PROVIDERS = {
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "key_env": "GEMINI_API_KEY",
        "models": ["gemini-2.5-flash", "gemini-2.5-flash-lite"],
    },
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "key_env": "GROQ_API_KEY",
        "models": ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
    },
}


@dataclass
class Debater:
    side: str       # "gov" or "opp"
    provider: str   # "gemini" or "groq"
    model: str
    api_key: str = ""

    def _client(self) -> OpenAI:
        cfg = PROVIDERS[self.provider]
        key = self.api_key.strip() or os.getenv(cfg["key_env"], "")
        if not key:
            raise ValueError(f"Missing API key: set {cfg['key_env']} in .env or paste it in the UI.")
        return OpenAI(api_key=key, base_url=cfg["base_url"])

    def speak(self, system: str, transcript: list, opening_hint: str) -> str:
        """transcript = [(side, text), ...]. Own turns -> assistant, opponent turns -> user."""
        msgs = [{"role": "system", "content": system}]
        if not transcript:
            msgs.append({"role": "user", "content": opening_hint})
        else:
            msgs.append({"role": "user", "content": "The debate is underway."})
            for side, text in transcript:
                msgs.append({"role": "assistant" if side == self.side else "user", "content": text})
            if transcript[-1][0] == self.side:
                msgs.append({"role": "user", "content": opening_hint})
        resp = self._client().chat.completions.create(
            model=self.model, messages=msgs, temperature=0.7, max_tokens=500
        )
        return resp.choices[0].message.content.strip()
