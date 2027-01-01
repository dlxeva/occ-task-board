# OCC 任务板：学生算力互助看板（实验）

这是 [Open Compute Commons 候选协议](https://github.com/dlxeva/open-compute-commons) 旁边的 GitHub 看板。现在的主用途是：**大学生在项目卡住或需要代跑作业时发请求，有空闲算力或空闲时间的人认领并帮忙**。请求人自己验收结果。日常分拣、匹配、认领和过期释放由 GitHub Actions 机器人完成，机器人以 `github-actions[bot]` 身份发言，不以仓库所有者身份发言。

**状态：仍是实验脚手架。目前没有活跃用户，没有试点，没有已接受结果。** 不要把示例或合成 JSON 当成真实贡献。

## 学生互助怎么走

1. [发布请求](../../issues/new?template=student-request.yml)：选择 `run-job` / `pr-help` / `other`，写清仓库链接、要做什么、GPU/显存、预计小时、数据规模、截止日期和期望产出。必须确认代码和数据可以公开或你有权分享，且课程/导师允许这次求助。不要提交密钥或个人数据。
2. 机器人检查必填项。缺项会评论并标 `status:needs-info`。齐全后标 `status:open`，并按显存等标签匹配已登记的志愿者硬件卡。
3. 志愿者评论 `/claim`。机器人记录认领和截止时间。认领人在**自己的机器**上运行；默认 Docker 且关闭网络。
4. 完成后评论 `/done`，或另开[结果表单](../../issues/new?template=student-result.yml)。必须包含日志、随机种子、环境信息和输出 sha256 校验和。缺项会被退回。
5. **只有原请求人**的 `/accept` 或 `/reject` 算验收。`/rework` 要求返工。机器人不会把 Issue 标成已接受，除非请求人发出了对应命令。
6. 过期或长时间无更新的认领会被放回队列。机器人定期发布打开/认领/提交/接受数量和中位耗时，不含个人分数或排名。

志愿者可先提交[硬件与空闲卡](../../issues/new?template=volunteer-card.yml)。

命令：`/claim` `/unclaim` `/done` `/accept` `/reject` `/rework` `/help`。

## 硬性边界

- 本仓库的机器人和 Actions **不会**执行 Issue、评论或 PR 里的任何代码、脚本或命令。
- 志愿者只处理可公开或已授权分享的数据，不索取、不使用任何人的账号凭证。
- 用个人消费级 AI 订阅（例如 ChatGPT / Claude 套餐）替别人跑任务**不被允许**。自有硬件或自费云/API 可以。
- 协助跑实验、修 bug 可以；代做计分作业或学位论文核心写作不可以。
- 机器人不合并 PR。PR 被合并也不等于结果被接受。

详见 [安全说明](SAFETY.md)、[治理](GOVERNANCE.md)、[贡献说明](CONTRIBUTING.md)、[所有者合并后设置](docs/OWNER_SETUP.md)。

## 可选公益轨道

早期的公益需求 / 单元 / 结果信封 / 争议表单仍保留，作为可选轨道。它**不会**阻塞学生互助请求，也不再要求维护者先人工审核才能发学生请求。公益结果 JSON 仍用 [`schemas/result.schema.json`](schemas/result.schema.json) 和 `scripts/check_results.py` 做结构检查。结构通过不等于语义验收。

[开放中的学生请求](../../issues?q=is%3Aissue+is%3Aopen+label%3Atype%3Astudent-request+label%3Astatus%3Aopen) · [志愿者卡](../../issues?q=is%3Aissue+is%3Aopen+label%3Atype%3Avolunteer)

---

# OCC Task Board: student compute mutual aid (experimental)

This GitHub board sits beside the [Open Compute Commons candidate protocol](https://github.com/dlxeva/open-compute-commons). Its main use now is: **a university student whose project is stuck, or who needs a job run, posts a request; people with idle compute or spare time claim and help**. The requesting student accepts or rejects the result. Day-to-day triage, matching, claims, and stale-claim release are done by a GitHub Actions bot that speaks as `github-actions[bot]`, never as the repository owner.

**Status: still an experimental scaffold. There are no active users, no pilot, and no accepted results yet.** Do not treat examples or synthetic JSON as real contributions.

## Student mutual-aid flow

1. [Open a request](../../issues/new?template=student-request.yml): choose `run-job` / `pr-help` / `other`, and state the repo link, what to run, GPU/VRAM, estimated hours, data size, deadline, and expected outputs. Confirm that the code and data can be public or that you have rights to share them, and that the course or advisor allows this help. Do not submit secrets or personal data.
2. The bot checks required fields. Missing items get a comment and `status:needs-info`. Complete requests become `status:open` and are matched to volunteer hardware cards.
3. A volunteer comments `/claim`. The bot records the claim and deadline. The volunteer runs the job on **their own machine**, defaulting to Docker with networking off.
4. When finished, comment `/done` or open the [result form](../../issues/new?template=student-result.yml). Logs, random seed, environment info, and output sha256 checksums are required. Incomplete submissions are sent back.
5. **Only the original requester's** `/accept` or `/reject` counts. `/rework` asks for another pass. The bot does not mark a request accepted without that command.
6. Expired or idle claims return to the queue. The bot periodically reports opened/claimed/submitted/accepted counts and median times, with no personal scores or rankings.

Volunteers can file a [hardware and availability card](../../issues/new?template=volunteer-card.yml) first.

Commands: `/claim` `/unclaim` `/done` `/accept` `/reject` `/rework` `/help`.

## Hard boundaries

- The bot and Actions in this repository **never** execute code, scripts, or commands from issues, comments, or pull requests.
- Volunteers handle only public or authorized-share data, and never ask for or use anyone's account credentials.
- Running jobs for others through personal consumer AI subscriptions (for example ChatGPT / Claude plans) is **not allowed**. Own hardware or self-paid cloud/API is fine.
- Running experiments or fixing bugs is OK; doing someone's graded coursework or thesis core writing is not.
- The bot never merges pull requests. A merged PR is not acceptance.

See [safety](SAFETY.md), [governance](GOVERNANCE.md), [contributing](CONTRIBUTING.md), and [owner setup after merge](docs/OWNER_SETUP.md).

## Optional public-interest track

The earlier public-interest request / unit / result-envelope / dispute forms remain as an optional track. They do **not** block student requests, and student requests no longer wait for a human maintainer review. Public-interest result JSON is still checked structurally with [`schemas/result.schema.json`](schemas/result.schema.json) and `scripts/check_results.py`. A structure pass is not semantic acceptance.

[Open student requests](../../issues?q=is%3Aissue+is%3Aopen+label%3Atype%3Astudent-request+label%3Astatus%3Aopen) · [Volunteer cards](../../issues?q=is%3Aissue+is%3Aopen+label%3Atype%3Avolunteer)
