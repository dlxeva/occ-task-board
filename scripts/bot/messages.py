"""Fixed bilingual bot comments. User text is quoted as data, never executed."""

from __future__ import annotations

from .safety import as_untrusted_text, sanitize_login

HELP_TEXT = """可用命令 / Commands:
- `/claim` 认领开放请求
- `/unclaim` 取消自己的认领
- `/done` 提交完成（须含日志、随机种子、环境信息、输出校验和）
- `/accept` 仅原请求人可接受
- `/reject` 仅原请求人可拒绝
- `/rework` 仅原请求人可要求返工
- `/help` 显示本说明

看板机器人不会执行 Issue、评论或 PR 中的任何代码。志愿者只在自己的机器上运行作业。
The board bot never executes code from issues, comments, or pull requests. Volunteers run jobs on their own machines.
"""


def missing_fields_comment(missing: list[str], secret_like: bool) -> str:
    lines = [
        "请求还不完整，暂不能进入认领队列。 / This request is incomplete and is not open for claims yet.",
        "",
        "请补全或修正： / Please complete or fix:",
    ]
    for item in missing:
        lines.append(f"- `{as_untrusted_text(item, 80)}`")
    if secret_like:
        lines.append("- 文本中疑似含有密钥或凭证，请删除后重新编辑。 / The text looks like it may contain a secret; remove it and edit the issue.")
    lines.append("")
    lines.append("编辑 Issue 正文后，机器人会重新检查。 / After you edit the issue body, the bot will check again.")
    return "\n".join(lines)


def opened_comment(task_type: str, vram_label: str, deadline: str | None, mentions: list[str]) -> str:
    mention_text = " ".join(f"@{login}" for login in mentions if sanitize_login(login))
    lines = [
        "请求已通过字段检查，进入开放队列。 / Required fields look complete; the request is open.",
        f"- 任务类型 / task: `{as_untrusted_text(task_type, 40)}`",
        f"- 显存标签 / VRAM label: `{as_untrusted_text(vram_label, 40)}`",
        f"- 截止日期 / deadline: `{as_untrusted_text(deadline or 'n/a', 40)}`",
        "",
        "志愿者请评论 `/claim`。完成后用 `/done` 并附上日志、随机种子、环境信息和 sha256 校验和。",
        "Volunteers comment `/claim`. When finished, comment `/done` with logs, random seed, environment info, and sha256 checksums.",
        "只有原请求人的 `/accept` 或 `/reject` 算验收。 / Only the original requester's `/accept` or `/reject` counts.",
    ]
    if mention_text:
        lines.extend(["", "硬件卡匹配的志愿者 / Volunteers whose hardware card fits:", mention_text])
    else:
        lines.extend(["", "目前没有匹配的志愿者硬件卡。任何人仍可 `/claim`。 / No matching volunteer card yet. Anyone may still `/claim`."])
    return "\n".join(lines)


def claimed_comment(login: str, deadline_iso: str, meta: str) -> str:
    return (
        f"@{sanitize_login(login) or 'unknown'} 已认领。 / claimed this request.\n"
        f"认领截止 / Claim deadline: `{as_untrusted_text(deadline_iso, 40)}`\n"
        "请在自己的机器上运行；默认 Docker 且关闭网络。不要索取任何账号凭证。\n"
        "Run on your own machine; default to Docker with networking off. Never ask for account credentials.\n"
        f"{meta}"
    )


def result_incomplete_comment(missing: list[str], secret_like: bool) -> str:
    lines = [
        "提交不完整，已退回。 / Incomplete submission sent back.",
        "必须包含：日志、随机种子、环境信息、输出校验和（sha256）。 / Required: logs, random seed, environment info, output checksums (sha256).",
        "",
    ]
    for item in missing:
        lines.append(f"- 缺少 / missing `{as_untrusted_text(item, 80)}`")
    if secret_like:
        lines.append("- 疑似密钥 / possible secret")
    return "\n".join(lines)


def submitted_comment(login: str) -> str:
    return (
        f"@{sanitize_login(login) or 'unknown'} 的提交字段齐全，等待原请求人验收。 / "
        "Submission fields are complete; waiting for the original requester.\n"
        "请求人请检查后评论 `/accept`、`/reject` 或 `/rework`。结构齐全不等于结果正确。\n"
        "Requester: comment `/accept`, `/reject`, or `/rework`. Completeness is not correctness."
    )


def accepted_comment() -> str:
    return (
        "原请求人已接受该结果。 / The original requester accepted this result.\n"
        "这不是维护者验收，也不表示仓库所有者审查过内容。 / "
        "This is not maintainer acceptance and does not mean the repository owner reviewed the content."
    )


def rejected_comment() -> str:
    return "原请求人已拒绝该结果。 / The original requester rejected this result."


def rework_comment() -> str:
    return (
        "原请求人要求返工。 / The original requester asked for rework.\n"
        "当前认领人可继续修改后再次 `/done`；若无人认领，请求回到开放队列。"
    )


def stale_release_comment(previous: str | None) -> str:
    who = sanitize_login(previous) or "unknown"
    return (
        f"认领已过期或长时间无更新，已释放回队列。先前认领人：@{who}。 / "
        f"The claim expired or went idle and was released. Previous claimer: @{who}."
    )


def optional_track_comment() -> str:
    return (
        "这是可选的公益轨道 Issue，不会阻塞学生互助请求。看板没有人工维护者审核步骤。 / "
        "This is an optional public-interest track issue and does not block student requests. "
        "There is no human maintainer review step."
    )


def volunteer_registered_comment() -> str:
    return (
        "志愿者硬件卡已登记。有匹配的开放请求时，机器人可能会在请求下提到你。 / "
        "Volunteer card registered. The bot may mention you on matching open requests."
    )


def pr_notice_comment(sensitive: bool) -> str:
    if sensitive:
        return (
            "此 PR 改动了工作流或机器人代码。机器人不会合并任何 PR，也不会执行 PR 中的代码。 / "
            "This pull request changes workflows or bot code. The bot never merges pull requests and never executes code from a PR."
        )
    return (
        "已看到该 PR。结果是否接受只由原请求人的 `/accept` 或 `/reject` 决定；合并 PR 不等于验收。 / "
        "Pull request noted. Acceptance is only the original requester's `/accept` or `/reject`; merging a PR is not acceptance."
    )
