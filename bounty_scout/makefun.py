"""make.fun 公开 API 客户端：只读 competitions 列表，无需 key。"""
import gzip
import json
import urllib.request

API = "https://make.fun/api/competitions?status=open&limit=100"


def fetch_competitions(url=API, timeout=30):
    headers = {"Accept": "application/json",
               "User-Agent": "bounty-scout/0.1 (Fly Hack-mas)"}
    try:
        import requests  # 有就用（代理/chunked 更稳），没有走标准库
        data = requests.get(url, headers=headers, timeout=timeout).json()
    except ImportError:
        req = urllib.request.Request(
            url, headers={**headers, "Accept-Encoding": "gzip"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            if resp.headers.get("Content-Encoding") == "gzip":
                raw = gzip.decompress(raw)
        data = json.loads(raw)
    return data.get("items", [])


# 网络不可达时的降级样例（明确标注 sample，字段结构与真实 API 一致）
SAMPLE = [
    {"slug": "sample-game-jam", "title": "[SAMPLE] Cozy Game Jam",
     "url": "/bounty/sample-game-jam", "deadline": "2099-01-01T00:00:00.000Z",
     "submissionCount": 120, "paidPlaces": 50, "entryFeeUsd": None,
     "potUsd": "500.00", "category": "Games"},
    {"slug": "sample-crowded", "title": "[SAMPLE] Mega Crowded Contest",
     "url": "/bounty/sample-crowded", "deadline": "2099-01-01T00:00:00.000Z",
     "submissionCount": 18000, "paidPlaces": 50, "entryFeeUsd": None,
     "potUsd": "500.00", "category": "Games"},
    {"slug": "sample-paid", "title": "[SAMPLE] Paid Entry Contest",
     "url": "/bounty/sample-paid", "deadline": "2099-01-01T00:00:00.000Z",
     "submissionCount": 10, "paidPlaces": 10, "entryFeeUsd": "1.00",
     "potUsd": "128.00", "category": "Games"},
]
