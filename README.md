# OCC Task Board — experimental scaffold

A GitHub-native public task board for the [Open Compute Commons (OCC) candidate protocol](https://github.com/dlxeva/open-compute-commons). It coordinates independently verifiable work units, not compute, subscriptions, accounts or credits. Participants choose compliant tools or work by hand.

**Status: scaffold only. No pilot, authorized dataset, committed requester, recruited volunteers or accepted results yet.** Do not claim or execute work until a maintainer opens a calibrated unit under an approved request. No live service or automated quality judgment exists.

## Workflow

1. [Propose a need](../../issues/new?template=request.yml): public-interest purpose, authorized input, output, acceptance and adoption commitment. No sensitive information. The maintainer verifies permission and assigns a willing reviewer before opening tasks.
2. [Define a unit](../../issues/new?template=unit.yml): one bounded input, output fields, deterministic checks and human review. Calibrate three units before making more: target **≤15 minutes to do, ≤2 minutes to verify** (initial hypotheses; measure actual times).
3. Claim an open unit by commenting. A maintainer confirms the claim, assigns the participant if possible and records the deadline. No assignment means no claim. Work independently; duplicate attempts only when the unit explicitly calls for them.
4. [Submit results](../../issues/new?template=result.yml) with the unit link, attempt ID, public result and evidence. For a PR, place the canonical JSON under `results/unit-N/attempt-ID.json` using the [result schema](schemas/result.schema.json); reference the unit and never overwrite another attempt.
5. Reviewer checks the actual input against the rubric and records accepted / rejected / rework, time and reason in the unit issue. The original requester separately confirms whether accepted output was used. Neither JSON validity nor PR merge means semantic acceptance.
6. After ten units or the prespecified time limit, publish a short report: tasks opened/claimed/submitted/accepted/adopted; median work and review time; manual baseline and total requester effort; failures; and whether to continue. No personal scores or rankings.

Read [governance](GOVERNANCE.md) and [contribution instructions](CONTRIBUTING.md). [Example result](examples/synthetic-result.json) is invented and must never count as a real contribution. GitHub profiles, issue history and PRs are public; participation here is not anonymous. Do not include personal data or private traces.

[Open unit queue](../../issues?q=is%3Aissue+is%3Aopen+label%3Atype%3Aunit+label%3Astatus%3Aopen) · [Needs a verifier](../../issues?q=is%3Aissue+is%3Aopen+label%3Aneeds-verifier)
