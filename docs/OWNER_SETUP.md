# 合并后所有者需要做的设置

机器人在合并到默认分支后才会真正处理 Issue。合并前请不要指望它已经在工作。

## 1. Actions 权限

打开仓库 **Settings → Actions → General**：

1. **Actions permissions**：允许本仓库运行 Actions（至少允许 GitHub 提供的 actions，以及本仓库工作流）。
2. **Workflow permissions**：选择 **Read and write permissions**。管理机器人需要给 Issue 加标签、评论和尝试指派。默认的只读 `GITHUB_TOKEN` 不够。
3. 不必勾选 “Allow GitHub Actions to create and approve pull requests”。机器人不会开 PR，也不会合并 PR。
4. 不要新增所有者个人访问令牌来替换 `GITHUB_TOKEN`。机器人必须继续以 `github-actions[bot]` 发言。

工作流文件本身已经声明最小权限；仓库级 Workflow permissions 仍需改成可写，否则 `issues: write` 会被仓库默认设置挡住。

## 2. 标签

机器人第一次运行时会尝试创建所需标签。若仓库设置禁止 Actions 创建标签，请手动添加：

`type:student-request` `type:volunteer` `type:student-result` `type:stats`  
`task:run-job` `task:pr-help` `task:other`  
`gpu:none` `gpu:8gb` `gpu:12gb` `gpu:16gb` `gpu:24gb` `gpu:48gb` `gpu:80gb`  
`status:needs-info` `status:open` `status:claimed` `status:submitted` `status:accepted` `status:rejected` `status:rework` `status:available`  
`needs-info`  
以及截止日期标签（按请求生成，例如 `deadline:2027-01-20`）。

原有 `type:request` `type:unit` `type:result` `type:dispute` 和旧状态标签可保留，供可选公益轨道使用。

## 3. 可选 LLM

规则逻辑不需要任何 API 密钥。若要让机器人在规则评论后附加一段改写说明：

1. **Settings → Secrets and variables → Actions → Secrets**：新增 secret，名称必须是 `LLM_API_KEY`，值为 OpenAI 兼容接口的密钥。
2. **同一页的 Variables**：
   - `LLM_BASE_URL`：例如 `https://api.openai.com/v1` 或其他兼容服务的 `/v1` 根路径。缺省时机器人使用 `https://api.openai.com/v1`。
   - `LLM_MODEL`：例如 `gpt-4o-mini` 或该服务上的模型名。缺省时机器人使用 `gpt-4o-mini`。
3. 保存后无需改代码。密钥缺失、变量缺失或调用失败时，机器人继续只用规则评论。

不要把密钥写进 Issue、文档或工作流文件。

## 4. 合并后快速确认

1. 确认 **Actions** 页能看到 `Board manager bot` 和 `Structure checks`。
2. 用测试账号开一张缺字段的学生请求，应看到机器人评论缺项。
3. 再开一张完整请求，应看到 `status:open`。
4. 确认评论作者是 `github-actions[bot]`，不是所有者账号。

---

# Owner setup after merge

The bot starts handling issues only after this change is on the default branch.

## 1. Actions permissions

Open **Settings → Actions → General**:

1. **Actions permissions**: allow Actions for this repository.
2. **Workflow permissions**: choose **Read and write permissions**. The manager bot must label, comment, and attempt assignment. The default read-only `GITHUB_TOKEN` is not enough.
3. You do not need “Allow GitHub Actions to create and approve pull requests”. The bot does not open or merge pull requests.
4. Do not replace `GITHUB_TOKEN` with the owner's personal access token. The bot must keep speaking as `github-actions[bot]`.

The workflow files already declare least privilege. The repository-level Workflow permissions still need to be writable, otherwise `issues: write` is blocked by the default setting.

## 2. Labels

On first run the bot tries to create the labels it needs. If Actions cannot create labels, add them manually:

`type:student-request` `type:volunteer` `type:student-result` `type:stats`  
`task:run-job` `task:pr-help` `task:other`  
`gpu:none` `gpu:8gb` `gpu:12gb` `gpu:16gb` `gpu:24gb` `gpu:48gb` `gpu:80gb`  
`status:needs-info` `status:open` `status:claimed` `status:submitted` `status:accepted` `status:rejected` `status:rework` `status:available`  
`needs-info`  
plus deadline labels generated from requests, for example `deadline:2027-01-20`.

Existing `type:request` `type:unit` `type:result` `type:dispute` labels can stay for the optional public-interest track.

## 3. Optional LLM

Rule-based logic needs no API key. To let the bot append a reworded note after the rule comment:

1. **Settings → Secrets and variables → Actions → Secrets**: add a secret named exactly `LLM_API_KEY` with an OpenAI-compatible API key.
2. **Variables** on the same page:
   - `LLM_BASE_URL`: for example `https://api.openai.com/v1` or another compatible `/v1` root. If unset, the bot uses `https://api.openai.com/v1`.
   - `LLM_MODEL`: for example `gpt-4o-mini` or the model name on that service. If unset, the bot uses `gpt-4o-mini`.
3. No code change is required after saving. If the key is missing, variables are missing, or the call fails, the bot continues with rule comments only.

Do not put the key in issues, docs, or workflow files.

## 4. Quick check after merge

1. Confirm that **Actions** shows `Board manager bot` and `Structure checks`.
2. Open a student request with missing fields from a test account; the bot should comment on the gaps.
3. Open a complete request; it should become `status:open`.
4. Confirm that comments are authored by `github-actions[bot]`, not the owner account.
