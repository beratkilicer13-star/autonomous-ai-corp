"""Optional AI model connector using an OpenAI-compatible chat API.

No provider is contacted unless AI_BASE_URL and AI_MODEL are configured.
Keep AI_API_KEY in your local environment; never commit it to Git.
"""
import json
import os
import urllib.error
import urllib.request


def generate_ai_summary(company_report):
    base_url = os.getenv("AI_BASE_URL", "").strip().rstrip("/")
    model = os.getenv("AI_MODEL", "").strip()
    api_key = os.getenv("AI_API_KEY", "").strip()

    if not base_url or not model:
        return (
            "AI MODEL NOT CONNECTED YET\n"
            "The planning engine is ready. Configure an OpenAI-compatible "
            "provider later to enable model-generated analysis."
        )

    endpoint = base_url if base_url.endswith("/chat/completions") else base_url + "/chat/completions"
    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are the planning assistant for a small, zero-budget "
                    "student project. Give practical, cautious suggestions. "
                    "Never claim actions were taken. Do not recommend spending "
                    "money, creating accounts, contacting people, or publishing "
                    "content without explicit human approval."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Review this company status report. Suggest the three most "
                    "useful next steps, explain assumptions, and identify what "
                    "needs human approval.\n\n" + company_report
                ),
            },
        ],
        "temperature": 0.3,
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = "Bearer " + api_key

    request = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError) as exc:
        return (
            "AI model request failed safely. The local CEO report is still available. "
            "Check provider settings and try again. "
            f"Technical detail: {type(exc).__name__}"
        )
