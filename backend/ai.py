import os

from openai import OpenAI


def get_client() -> OpenAI:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not set")
    return OpenAI(api_key=api_key)


def ask_ai(messages):
    client = get_client()
    res = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        max_tokens=900,
    )
    return res.choices[0].message.content


def analyze_code(code, lint):
    return ask_ai([
        {"role": "system", "content": "You are a senior software engineer."},
        {"role": "user", "content": f"Analyze code:\n{code}\nErrors:\n{lint}"},
    ])


def fix_code(code):
    return ask_ai([
        {"role": "user", "content": f"Fix this code:\n{code}"},
    ])


def chat(history, message):
    messages = history + [{"role": "user", "content": message}]
    return ask_ai(messages)
