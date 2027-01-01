# 如何参与

先读 [README](README.md) 和 [SAFETY](SAFETY.md)。看板仍是实验性质：没有活跃用户，没有试点，没有已接受结果。

## 请求人

- 用学生互助表单发请求。只提交可公开或你有权分享的代码与数据。
- 确认课程或导师允许这次协助。不要请人代做计分作业或学位论文核心写作。
- 结果出来后，由你本人评论 `/accept`、`/reject` 或 `/rework`。其他人的验收命令无效。
- 不要粘贴密钥、学号、成绩、私人聊天或未公开数据。

## 志愿者

- 可先登记硬件与空闲卡，再在开放请求下 `/claim`。
- 只使用自有硬件或自费云/API。不要用个人消费级 AI 订阅替别人跑任务。
- 在自己的机器上运行。默认 Docker，网络关闭。不要执行来路不明的额外命令，不要索取请求人的账号。
- `/done` 时提交日志、随机种子、环境信息和 sha256 校验和。
- 贡献以 MIT 许可进入本仓库讨论；不要提交你无权分享的材料。

## 改看板代码

本地运行：

```bash
python3 scripts/check_results.py examples/synthetic-result.json
python3 -m unittest discover -s tests -v
python3 scripts/check_workflows.py
```

结构检查只验证信封格式。机器人规则测试不访问网络。Pull request 的结果目录检查不会执行提交里的代码。

---

# How to contribute

Read the [README](README.md) and [SAFETY](SAFETY.md) first. The board is still experimental: no active users, no pilot, and no accepted results yet.

## Requesters

- Open a student mutual-aid request. Share only code and data that can be public or that you have rights to share.
- Confirm that the course or advisor allows this help. Do not ask others to complete graded coursework or thesis core writing.
- After a result arrives, you comment `/accept`, `/reject`, or `/rework`. Acceptance commands from anyone else are ignored.
- Do not paste secrets, student IDs, grades, private chats, or unpublished data.

## Volunteers

- You may register a hardware card, then `/claim` an open request.
- Use only your own hardware or self-paid cloud/API. Do not run jobs for others through a personal consumer AI subscription.
- Run on your own machine. Default to Docker with networking off. Do not ask for the requester's accounts.
- With `/done`, include logs, random seed, environment info, and sha256 checksums.
- Discussion in this repository is under the MIT license; do not submit material you cannot share.

## Changing board code

```bash
python3 scripts/check_results.py examples/synthetic-result.json
python3 -m unittest discover -s tests -v
python3 scripts/check_workflows.py
```

Structure checks only validate envelopes. Bot rule tests do not need the network. Result-directory checks on pull requests do not execute submitted code.
