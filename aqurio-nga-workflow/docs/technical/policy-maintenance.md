# Policy maintenance

Customer **policy JSON** in git must stay aligned with **List Management (LM)**
and with what LiveKit serves in each environment.

Policy JSON lives under a **root-level `policies/`** folder on the customer
host (environment subfolders such as `policies/qa/`, `policies/uat/`,
`policies/prod/` as that host prefers). Do not scatter policy SoT elsewhere.

## Preferred workflow

1. **Edit in GitLab first** — change the policy JSON under that root
   `policies/` tree, review it like application code, and merge.
2. **Then copy into List Management** — generate the upload CSV
   (`generate-policies-csv`) and upload / attach per
   [`deployment.md`](deployment.md). Do not treat LM as the place to author
   production policy truth.
3. **Reflect any emergency LM edits back into git** the same day — if someone
   had to patch LM under time pressure, the matching JSON in git must catch up
   immediately with a conventional commit.

## Rules

1. **Mirror** — every policy field uploaded to List Management must exist in
   the consumer's policy JSON under git (same location ids, TNs, and document
   bodies unless a documented QA-only delta says otherwise).
2. **Track versions** — policy batches go through git review; do not rely on
   LM-only edits for production truth.

## CSV generation

Use the `generate-policies-csv` skill to build List Management upload CSVs
from policy JSON (`location_name`, `policy_key_tn`, `policy_key_loc`,
`policy_subkey`, `policy`, `extra`). Read this page for **why** git leads and
LM follows; the skill covers **how** to format the CSV.

## QA mock transfer destination

For QA smoke tests that exercise a transfer without calling a real customer
transfer center, policy may use the internal mock transfer destination
`+19543808948`. A caller transferred there hears only a brief confirmation that
the transfer succeeded. Document and wire this number in policy JSON / LM —
not in skills or llmwiki. This page (and a short pointer from
[`deployment.md`](deployment.md)) is the allowed documentation home for that
TN; see the SIP TN carve-out in [`INVARIANTS.md`](INVARIANTS.md).

## Out of scope here

Bulk upload to List Management, environment promotion, and LiveKit policy
attach steps live in [`deployment.md`](deployment.md) and the consumer annex.
Operator console TN groups: [`operator-console.md`](operator-console.md).
