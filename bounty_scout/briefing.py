"""简报生成：模型版优先，无 key/失败时模板降级。"""
from datetime import datetime, timezone

from .model import model_brief


def template_brief(ranked, source_note):
    lines = [
        f"# Bounty Scout 每日简报 {datetime.now(timezone.utc):%Y-%m-%d}",
        "",
        f"数据来源：{source_note}。规则：只看免费赛，按奖池÷拥挤度排序，太挤跳过。",
        "",
        "| 排名 | 比赛 | 奖池 | 获奖名额 | 提交量 | 拥挤度 | 剩余 | 判断 |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, c in enumerate(ranked[:10], 1):
        url = "https://make.fun" + (c.get("url") or f"/bounty/{c['slug']}")
        lines.append(
            f"| {i} | [{c['title']}]({url}) | ${c['_pot']:.0f} | {c['_places']} "
            f"| {c['_subs']} | {c['_crowd']}x | {c['_hours_left']}h | {c['_verdict']} |"
        )
    top = [c for c in ranked if c["_verdict"] == "值得打"][:3]
    lines += ["", "## 今日推荐"]
    if top:
        for c in top:
            lines.append(
                f"- **{c['title']}**：奖池 ${c['_pot']:.0f}、{c['_places']} 个获奖名额、"
                f"当前 {c['_subs']} 提交（拥挤度 {c['_crowd']}x），还剩 {c['_hours_left']} 小时。"
            )
    else:
        lines.append("- 今天没有不挤的免费赛，休息，不硬打。")
    lines += ["", "---", "Keys stay in Connectors. The agent just works."]
    return "\n".join(lines) + "\n"


def make_briefing(ranked, source_note):
    """返回 (markdown, 模式说明)。"""
    table = template_brief(ranked, source_note)
    ai = model_brief(ranked[:5])
    if ai:
        return table + "\n## AI 点评\n\n" + ai + "\n", "模型简报（OpenRouter connector）"
    return table, "模板简报（无模型 key 或模型调用失败，已降级）"
