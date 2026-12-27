"""落盘与提醒：Box 上传 + GitHub issue。凭据全走环境变量。

在 Sprite 上经 connector 网关调用（key 不进 Sprite）；本机调试可填
直连 token。未配置时静默跳过并返回说明，不报错。
"""
import json
import os
import urllib.request
import uuid


def _post(url, data, headers, timeout=30):
    req = urllib.request.Request(url, data=data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read() or b"{}")


def upload_to_box(filename, content):
    """BOX_API_BASE 指向 Box connector 网关或 https://upload.box.com/api/2.0；
    BOX_ACCESS_TOKEN 为网关凭证/直连 token；BOX_FOLDER_ID 指定文件夹。"""
    base = os.environ.get("BOX_API_BASE", "").rstrip("/")
    token = os.environ.get("BOX_ACCESS_TOKEN", "")
    folder = os.environ.get("BOX_FOLDER_ID", "0")
    if not base or not token:
        return "Box 未配置，跳过上传"
    boundary = uuid.uuid4().hex
    attrs = json.dumps({"name": filename, "parent": {"id": folder}})
    body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"attributes\"\r\n\r\n{attrs}\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{filename}\"\r\n"
        f"Content-Type: text/markdown\r\n\r\n{content}\r\n--{boundary}--\r\n"
    ).encode()
    try:
        _post(base + "/files/content", body,
              {"Authorization": f"Bearer {token}",
               "Content-Type": f"multipart/form-data; boundary={boundary}"})
        return f"已上传 Box：{filename}"
    except Exception as e:
        return f"Box 上传失败：{e}"


def open_github_issue(title, body_md):
    """GITHUB_API_BASE 指向 GitHub connector 网关或 https://api.github.com；
    GITHUB_TOKEN 为网关凭证/直连 token；GITHUB_REPO 形如 owner/repo。"""
    base = os.environ.get("GITHUB_API_BASE", "https://api.github.com").rstrip("/")
    token = os.environ.get("GITHUB_TOKEN", "")
    repo = os.environ.get("GITHUB_REPO", "")
    if not token or not repo:
        return "GitHub 未配置，跳过开 issue"
    try:
        data = _post(f"{base}/repos/{repo}/issues",
                     json.dumps({"title": title, "body": body_md}).encode(),
                     {"Authorization": f"Bearer {token}",
                      "Accept": "application/vnd.github+json",
                      "Content-Type": "application/json"})
        return f"已开 GitHub issue：{data.get('html_url', '')}"
    except Exception as e:
        return f"GitHub issue 失败：{e}"
