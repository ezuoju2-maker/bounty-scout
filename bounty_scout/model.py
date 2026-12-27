"""模型简报：OpenAI 兼容接口，base_url/key 从环境变量读。

在 Fly Sprite 上运行时，MODEL_BASE_URL 指向 OpenRouter connector 网关
（http://sprite.internal/v1/gateway/openrouter/<connection_id>/v1），
key 存在 connector 里、不进 Sprite；本机直连 OpenRouter 时填
https://openrouter.ai/api/v1 + 自己的免费 key。无 key 时返回 None，
上层用模板简报降级，demo 不翻车。
"""
import json
import os
import urllib.request


def model_brief(ranked_top):
    base = os.environ.get("MODEL_BASE_URL", "").rstrip("/")
    key = os.environ.get("MODEL_API_KEY", "")
    model = os.environ.get("MODEL_NAME", "meta-llama/llama-3.3-70b-instruct:free")
    if not base or not key:
        return None
    lines = [
        f"- {c['title']}: pot ${c['_pot']:.0f}, {c['_places']} paid places, "
        f"{c['_subs']} submissions, crowd {c['_crowd']}x, {c['_hours_left']}h left"
        for c in ranked_top
    ]
    prompt = (
        "You are Bounty Scout, a personal agent for an indie developer. "
        "Write a one-page bilingual (Chinese first, then English) briefing "
        "recommending which of these free bounty competitions to enter, "
        "based on prize pool vs crowding. Be concise and specific.\n\n"
        + "\n".join(lines)
    )
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 800,
    }).encode()
    req = urllib.request.Request(
        base + "/chat/completions", data=body,
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {key}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
        return data["choices"][0]["message"]["content"].strip()
    except Exception:
        return None  # 免费模型限流/失败也计次，降级模板
