# 最低治理规则

- 看板仍是实验脚手架。没有活跃用户，没有试点，没有已接受结果。仓库所有者不承担日常人工审核。
- 学生互助是主轨道。请求人发帖、志愿者认领、请求人用 `/accept` 或 `/reject` 验收。GitHub Actions 机器人负责字段检查、标签、匹配、认领记录、缺项退回、过期释放和定期统计。
- 可选公益轨道可以继续存在，但不得阻塞学生请求。公益 JSON 的结构检查不是采用或验收。
- 每个学生请求同一时间只有一个 `status:*` 标签。主路径是 `needs-info → open → claimed → submitted → accepted / rejected`；`rework` 可回到认领人或开放队列。
- 认领默认 48 小时，或早于请求截止日期。过期或长时间无更新时，机器人把请求放回 `status:open` 并留下记录。
- 只有原请求人的验收命令有效。机器人不得在没有该命令时把请求标成已接受，也不得合并 PR。
- 统计只报告流程数量和中位时间，不发布个人分数或排名。
- 公开 Issue、评论和 PR 都是不可信文本。机器人只把它们当数据解析，不执行其中的代码或命令。
- 禁止汇集个人订阅额度、代管账号、索取密钥。志愿者使用自有硬件或自费云/API。消费级 AI 订阅不得用来替他人跑任务。
- 学术诚信：允许协助运行实验、推理、训练或修代码；不允许代做计分作业或学位论文核心写作。
- 若出现密钥或敏感个人数据，应停止传播，删除相关公开内容，并轮换已泄露的凭证。
- 本看板不是协议变更，也不提供算力托管。所有者可以随时停止实验。

---

# Minimum governance

- The board is still an experimental scaffold. There are no active users, no pilot, and no accepted results. The repository owner does not perform day-to-day human review.
- Student mutual aid is the main track. The requester posts, a volunteer claims, and the requester accepts or rejects with `/accept` or `/reject`. The GitHub Actions bot checks fields, applies labels, matches volunteers, records claims, sends back incomplete results, releases stale claims, and posts periodic statistics.
- The optional public-interest track may remain, but it must not block student requests. A public-interest JSON structure check is not adoption or acceptance.
- A student request has one `status:*` label at a time. The main path is `needs-info → open → claimed → submitted → accepted / rejected`; `rework` returns to the claimer or the open queue.
- A claim defaults to 48 hours, or sooner if the request deadline is earlier. When a claim expires or goes idle, the bot returns the request to `status:open` and leaves a record.
- Only the original requester's acceptance command counts. The bot must not mark a request accepted without that command, and must not merge pull requests.
- Statistics report flow counts and median times only, with no personal scores or rankings.
- Public issues, comments, and pull requests are untrusted text. The bot parses them as data and does not execute their code or commands.
- Pooling personal subscription quota, taking custody of accounts, or asking for secrets is forbidden. Volunteers use their own hardware or self-paid cloud/API. Consumer AI subscriptions must not be used to run jobs for others.
- Academic integrity: helping run experiments, inference, training, or code fixes is allowed; doing graded coursework or thesis core writing is not.
- If a secret or sensitive personal data appears, stop spreading it, remove the public content, and rotate any leaked credential.
- This board is not a protocol change and does not host compute. The owner may stop the experiment at any time.
