# Deployment

How a change and a site policy reach QA and production. Branch roles,
rebases, and MR checks live in [git-workflow.md](git-workflow.md). Ship steps
are in the `ship-a-change` skill. Job names and health checks come from the
consumer annex.

## Engineer deploy and connect (LiveKit + Operator Console)

Procedure for connecting a graph to dialable numbers after code is on the
deploy line. TN group naming and Graph Agent / Policy JSON shapes live in
[operator-console.md](operator-console.md). Policy git ↔ List Management
rules: [policy-maintenance.md](policy-maintenance.md).

1. **Land on the deploy line and confirm deploy.** Merge (or promote) onto the
   branch the engineer is deploying (`develop`, `staging`, or `main` — or the
   annex names) and ensure that branch's deploy succeeds in GitLab CI (job
   names in the annex).
2. **Provision the phone number.** Route it to **PROD LiveKit** (contact
   Julius or Brandon on the IP side). Place the number in the correct Operator
   Console TN group (`dev_ib`, `qa_ib`, `prod_ib`, `*_ob`, and peers — see
   [operator-console.md](operator-console.md)).
3. **Set up the policy list** in List Management. Author or update policy JSON
   under the customer host's root-level `policies/` folder, then build the
   upload CSV with `generate-policies-csv` and upload per
   [policy-maintenance.md](policy-maintenance.md).
4. **Point the TN group at the Function App and LM list.** In Operator Console,
   set the TN group's **Graph Agent** settings to the Function App domain and
   **Policy** settings to the LM list (JSON examples in
   [operator-console.md](operator-console.md)). Find the Function App domain in
   Azure by locating the Function App in the correct resource group: the **QA**
   resource group for `develop` / `staging` Function Apps, or the **PROD**
   resource group for `main`.
5. **Smoke-test** by calling the number. For QA transfer paths that must not
   reach a real customer transfer center, use the mock transfer destination
   documented in [policy-maintenance.md](policy-maintenance.md).

## Code path

1. Feature work on a branch cut per [git-workflow.md](git-workflow.md).
2. Rebase onto the MR target parent. Run the full unit suite, `compileall`,
   and `pyright` — every time before opening or updating the MR.
3. Code review, then a **human** merges the MR (agents never merge).
4. Manual deploy jobs on `staging` (QA) and `main` (PROD) after CI is green,
   unless the annex declares a different branch/deploy map. See
   `ship-a-change` for the annex job names and health checks.

Feature MRs target `develop` per `docs/technical/git-workflow.md`. Promote through
`staging` (QA) and `main` (PROD) on the deploy line. Confirm any deviation
in the annex.

## Blue / green Function Apps

Green and blue are separate Function Apps. **Green** is typically UAT; **blue**
is typically production. The implementation engineer sets each environment's
Function App domain in Operator Console (Graph Agent settings). There is no
canary deployment process today. Pipeline job names and health checks come from
the consumer annex; shared job language is in `ship-a-change`.

After deploying, check `GET /api/health` on the Function App.

## Policy path

Site behavior is often policy JSON plus List Management and LiveKit wiring.
Policy files live in the **customer host** under a root-level `policies/`
folder (one file per location or test location; environment subfolders as
that host prefers).

1. Author or update the policy JSON under that root `policies/` tree.
2. For List Management bulk upload, convert JSON to CSV with
   `generate-policies-csv` (output stays in `policies/`).
3. Upload the CSV (or the LM payload) to List Management.
4. Record the LM list ID and attach numbers via Operator Console Policy
   settings (see [operator-console.md](operator-console.md)).
5. For a new deployment, ensure each phone number's TN group Graph Agent URL
   points at that deployment's Function App domain.

Overlay and promotion rules, and FAQ authoring rules when used, live as
instance docs in the consumer (paths in the annex).

## Related Confluence

- [Core Scheduling Agent Release Versions](https://advantone.atlassian.net/wiki/spaces/AET/pages/4975525894/Core+Scheduling+Agent+Release+Versions)
- [NGA LiveKit](https://advantone.atlassian.net/wiki/spaces/DEVDOCS/pages/4969594892/NGA+LiveKit)

Consumers record dialed TNs, LiveKit version, LM list IDs, and Function App
domains under the annex **Deployment inventory** heading
([consumer-annex-schema.md](consumer-annex-schema.md)).
