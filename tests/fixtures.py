COMPLETE_REQUEST = """
### 任务类型 / Task type

run-job 运行作业

### 仓库或代码链接 / Repository or code link

https://github.com/example/student-exp

### 需要做什么 / What to run or help with

Run the public evaluation script and report accuracy.

### GPU 类型 / GPU type

NVIDIA RTX 4090

### 显存需求 / VRAM needed

24 GB

### 预计耗时（小时） / Estimated hours

3

### 数据规模 / Data size

2 GB public dataset

### 截止日期 / Deadline

2027-01-20

### 期望产出 / Expected outputs

metrics.json and logs

### 确认事项 / Confirmations

- [x] 代码和数据可以公开，或我有权分享给志愿者。 / Code and data can be public, or I have rights to share them.
- [x] 本次求助已被课程或导师允许（如适用）。 / This help is allowed by my course or advisor (if applicable).
- [x] 我没有提交密钥、账号凭证或个人敏感数据。 / I have not included secrets, credentials, or personal sensitive data.
"""

INCOMPLETE_REQUEST = """
### 任务类型 / Task type

run-job 运行作业

### 仓库或代码链接 / Repository or code link

https://github.com/example/student-exp
"""

VOLUNTEER_CARD = """
### 可协助类型 / Help types

- [x] run-job 运行作业
- [ ] pr-help 协助 PR / 修代码
- [ ] other 其他

### GPU 类型 / GPU type

NVIDIA RTX 4090

### 可用显存 / Available VRAM

24 GB

### 每周可投入小时 / Hours available per week

8

### 空闲时间说明 / Availability notes

Weekday evenings

### 资源来源 / Resource source

自有硬件 / Own hardware

### 确认事项 / Confirmations

- [x] 我使用自有硬件或自费云/API，不使用个人消费级 AI 订阅替他人跑任务。 / I use own hardware or self-paid cloud/API, not a personal consumer AI subscription on others' behalf.
- [x] 我不会索取或使用请求方的任何账号凭证。 / I will not ask for or use any requester account credentials.
- [x] 运行他人代码时，我默认使用 Docker 并关闭网络，且只处理可公开或已授权分享的数据。 / When running others' code I default to Docker with networking off, and only public or authorized-share data.
"""

COMPLETE_DONE = """
/done
logs: epoch 1 loss 0.2
seed: 42
environment: Ubuntu 24.04, CUDA 12.4, RTX 4090, docker --network none
checksums: sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa metrics.json
outputs: metrics.json
"""

INCOMPLETE_DONE = """
/done
logs: only logs
"""
