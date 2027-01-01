# 安全说明

## 机器人不执行外来代码

GitHub Actions 管理机器人只读取事件 JSON，用规则解析表单和固定斜杠命令。它不会：

- 运行 Issue、评论、PR 描述或附件中的脚本；
- 把用户文本拼进 shell；
- 检出并执行来自 PR 的机器人代码（管理流程只检出默认分支上的可信代码）；
- 使用 `pull_request_target`。

志愿者若运行请求中的代码，必须在自己的环境中进行，并默认使用 Docker、关闭网络。看板不提供运行器。

## 不可信文本与可选 LLM

Issue / 评论 / PR 文本一律视为不可信数据。固定命令集之外的文字不会改变看板状态。

可选 LLM 只用于改写提示语气。没有 `LLM_API_KEY` 时跳过。LLM 输出会被去掉 `@` 提及和行首 `/` 命令，且不会被当成命令执行。LLM 不能让机器人合并 PR、接受结果或执行代码。

## 权限

管理流程权限为：`contents: read`、`issues: write`、`pull-requests: write`。没有 `contents: write`，因此不能推送提交或合并。评论作者是 `github-actions[bot]`。不要把 `GITHUB_TOKEN` 换成所有者的个人访问令牌。

## 数据与账号

只接受可公开或已授权分享的材料。不要提交密钥、个人数据和私人链接。不要把任何人的 ChatGPT / Claude 等消费级订阅拿来替别人跑任务。

---

# Safety

## The bot does not execute foreign code

The GitHub Actions manager bot only reads the event JSON and parses forms plus a fixed slash-command set. It does not:

- run scripts from issues, comments, pull-request bodies, or attachments;
- interpolate user text into a shell;
- check out and execute bot code from a pull request (the manager workflow checks out trusted default-branch code);
- use `pull_request_target`.

If a volunteer runs code from a request, they must do so in their own environment, defaulting to Docker with networking off. The board provides no runner.

## Untrusted text and the optional LLM

Issue, comment, and pull-request text is untrusted data. Text outside the fixed command set does not change board state.

The optional LLM only rewords notices. If `LLM_API_KEY` is absent, the step is skipped. LLM output has `@` mentions and leading `/` commands neutralized, and is never executed as a command. The LLM cannot make the bot merge a pull request, accept a result, or run code.

## Permissions

The manager workflow permissions are `contents: read`, `issues: write`, and `pull-requests: write`. There is no `contents: write`, so the bot cannot push commits or merge. Comments are authored as `github-actions[bot]`. Do not replace `GITHUB_TOKEN` with the owner's personal access token.

## Data and accounts

Only public or authorized-share material is accepted. Do not submit secrets, personal data, or private links. Do not use anyone's ChatGPT / Claude or other consumer subscription to run jobs for others.
