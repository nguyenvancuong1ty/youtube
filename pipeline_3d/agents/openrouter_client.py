#!/usr/bin/env python3
"""
Robust OpenRouter API Client with Auto-Repair JSON & Retry Logic
"""
import os
import sys
import json
import re
import urllib.request
import urllib.error
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent.parent.parent / ".env"


def get_api_key() -> str:
    """Retrieve OPENROUTER_KEY from environment or .env file."""
    api_key = os.environ.get("OPENROUTER_KEY")
    if api_key:
        return api_key
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
            if line.startswith("OPENROUTER_KEY="):
                return line.split("=", 1)[1].strip()
    raise ValueError("OPENROUTER_KEY not found in environment or .env file!")


def repair_json_string(s: str) -> str:
    """Clean and repair common LLM JSON syntax errors."""
    cleaned = s.strip()
    if "```json" in cleaned:
        cleaned = cleaned.split("```json", 1)[1].split("```", 1)[0]
    elif "```" in cleaned:
        cleaned = cleaned.split("```", 1)[1].split("```", 1)[0]
    cleaned = cleaned.strip()

    # 1. Remove JS style single line comments
    cleaned = re.sub(r'//.*', '', cleaned)
    # 2. Remove trailing commas before } or ]
    cleaned = re.sub(r',\s*([\}\]])', r'\1', cleaned)
    # 3. Add missing commas between lines: e.g. "val"\n"key" -> "val",\n"key"
    cleaned = re.sub(r'([0-9"truefalsenull\}\]])\s*\n\s*(")', r'\1,\n\2', cleaned)
    
    # 4. Auto-close truncated JSON
    open_curly = cleaned.count("{") - cleaned.count("}")
    open_square = cleaned.count("[") - cleaned.count("]")
    if open_curly > 0 or open_square > 0:
        if cleaned.count('"') % 2 != 0:
            cleaned += '"'
        cleaned += ("]" * max(0, open_square)) + ("}" * max(0, open_curly))

    return cleaned


def parse_llm_json(content: str) -> dict:
    """Try multiple extraction and repair strategies to parse JSON from LLM output."""
    cleaned = repair_json_string(content)
    
    # Attempt 1: Direct parse
    try:
        return json.loads(cleaned)
    except Exception:
        pass

    # Attempt 2: Extract outermost {...}
    match = re.search(r'(\{[\s\S]*\})', cleaned)
    if match:
        candidate = re.sub(r',\s*([\}\]])', r'\1', match.group(1))
        try:
            return json.loads(candidate)
        except Exception:
            pass

    # Attempt 3: Strip non-printable and retry
    filtered = "".join(ch for ch in cleaned if ord(ch) >= 32 or ch in "\n\r\t")
    return json.loads(filtered)


def call_openrouter(
    prompt: str,
    system_prompt: str = "You are an expert 3D Cinematographer and Director.",
    model: str = "google/gemini-3.6-flash",
    json_mode: bool = True,
    temperature: float = 0.2,
    max_tokens: int = 8000,
    retries: int = 2
) -> dict | str:
    """Call OpenRouter API with auto-repair and retry on malformed JSON."""
    api_key = get_api_key()
    url = "https://openrouter.ai/api/v1/chat/completions"

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/nguyenvancuong1ty/youtube",
        "X-Title": "Antigravity 3D Video Production Engine"
    }

    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    if json_mode:
        payload["response_format"] = {"type": "json_object"}

    data = json.dumps(payload).encode("utf-8")

    last_err = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=data, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=120) as response:
                res_body = response.read().decode("utf-8")
                res_json = json.loads(res_body)
                content = res_json["choices"][0]["message"]["content"]
                
                if json_mode:
                    return parse_llm_json(content)
                return content
        except Exception as e:
            last_err = e
            if attempt < retries:
                # Lower temperature for next attempt
                payload["temperature"] = 0.0
                data = json.dumps(payload).encode("utf-8")
                continue

    raise RuntimeError(f"Failed calling OpenRouter after {retries+1} attempts: {last_err}")
