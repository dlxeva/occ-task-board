"""Fixed labels, commands, and form field aliases. No user text is executed."""

from __future__ import annotations

BOT_LOGIN = "github-actions[bot]"
OWNER_LOGIN = "dlxeva"

COMMANDS = ("claim", "unclaim", "done", "accept", "reject", "rework", "help")

STATUS_LABELS = (
    "status:needs-info",
    "status:open",
    "status:claimed",
    "status:submitted",
    "status:accepted",
    "status:rejected",
    "status:rework",
    "status:blocked",
    "status:in-review",
    "status:available",
)

TYPE_LABELS = (
    "type:student-request",
    "type:volunteer",
    "type:student-result",
    "type:request",
    "type:unit",
    "type:result",
    "type:dispute",
    "type:stats",
)

TASK_LABELS = ("task:run-job", "task:pr-help", "task:other")

VRAM_BUCKETS = (
    (0, "gpu:none"),
    (8, "gpu:8gb"),
    (12, "gpu:12gb"),
    (16, "gpu:16gb"),
    (24, "gpu:24gb"),
    (48, "gpu:48gb"),
    (80, "gpu:80gb"),
)

CLAIM_HOURS_DEFAULT = 48
STALE_IDLE_HOURS = 48
MAX_VOLUNTEER_MENTIONS = 8
MAX_COMMENT_CHARS = 60000

STUDENT_REQUEST_FIELDS = {
    "task_type": ("任务类型", "task type"),
    "repo_link": ("仓库或代码链接", "repository or code link", "repo"),
    "what_to_run": ("需要做什么", "what to run"),
    "gpu_type": ("gpu 类型", "gpu type"),
    "vram": ("显存需求", "vram needed"),
    "est_hours": ("预计耗时", "estimated hours"),
    "data_size": ("数据规模", "data size"),
    "deadline": ("截止日期", "deadline"),
    "expected_outputs": ("期望产出", "expected outputs"),
}

VOLUNTEER_FIELDS = {
    "help_types": ("可协助类型", "help types"),
    "gpu_type": ("gpu 类型", "gpu type"),
    "vram": ("可用显存", "available vram"),
    "hours_per_week": ("每周可投入小时", "hours available per week"),
    "availability": ("空闲时间说明", "availability notes"),
    "resource_locus": ("资源来源", "resource source"),
}

STUDENT_RESULT_FIELDS = {
    "request_link": ("对应请求", "request issue link"),
    "logs": ("运行日志", "logs"),
    "seed": ("随机种子", "random seed"),
    "environment": ("环境信息", "environment info"),
    "checksums": ("输出校验和", "output checksums"),
    "outputs": ("产出位置或摘要", "output location or summary"),
}

REQUIRED_STUDENT_REQUEST = tuple(STUDENT_REQUEST_FIELDS)
REQUIRED_VOLUNTEER = tuple(VOLUNTEER_FIELDS)
REQUIRED_STUDENT_RESULT = tuple(STUDENT_RESULT_FIELDS)

LABEL_SPECS = {
    "type:student-request": ("1D76DB", "Student compute or help request"),
    "type:volunteer": ("0E8A16", "Volunteer hardware and availability card"),
    "type:student-result": ("5319E7", "Student mutual-aid result"),
    "type:request": ("1D76DB", "Optional public-interest request"),
    "type:unit": ("1D76DB", "Optional public-interest unit"),
    "type:result": ("1D76DB", "Optional public-interest result"),
    "type:dispute": ("B60205", "Dispute or correction"),
    "type:stats": ("C5DEF5", "Periodic board statistics"),
    "task:run-job": ("FBCA04", "Run experiment, inference, or training"),
    "task:pr-help": ("FBCA04", "Help with a pull request or code fix"),
    "task:other": ("FBCA04", "Other mutual-aid help"),
    "gpu:none": ("BFD4F2", "No GPU required or offered"),
    "gpu:8gb": ("BFD4F2", "About 8 GB VRAM"),
    "gpu:12gb": ("BFD4F2", "About 12 GB VRAM"),
    "gpu:16gb": ("BFD4F2", "About 16 GB VRAM"),
    "gpu:24gb": ("BFD4F2", "About 24 GB VRAM"),
    "gpu:48gb": ("BFD4F2", "About 48 GB VRAM"),
    "gpu:80gb": ("BFD4F2", "80 GB or more VRAM"),
    "status:needs-info": ("E99695", "Waiting for required fields"),
    "status:open": ("0E8A16", "Open for claims"),
    "status:claimed": ("FBCA04", "Claimed by a volunteer"),
    "status:submitted": ("1D76DB", "Result submitted, awaiting requester"),
    "status:accepted": ("0E8A16", "Accepted by the original requester"),
    "status:rejected": ("B60205", "Rejected by the original requester"),
    "status:rework": ("D93F0B", "Requester asked for rework"),
    "status:blocked": ("000000", "Blocked"),
    "status:in-review": ("C5DEF5", "In review"),
    "status:available": ("0E8A16", "Volunteer card is available"),
    "needs-info": ("E99695", "Missing required information"),
    "needs-verifier": ("FBCA04", "Optional track still needs a reviewer"),
}

SECRET_PATTERNS = (
    r"ghp_[A-Za-z0-9]{20,}",
    r"github_pat_[A-Za-z0-9_]{20,}",
    r"sk-[A-Za-z0-9]{20,}",
    r"AKIA[0-9A-Z]{16}",
    r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----",
    r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*\S{8,}",
)
