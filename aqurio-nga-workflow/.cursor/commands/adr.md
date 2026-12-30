# Create an Architecture Decision Record

Create a new ADR in `docs/technical/adr/` from the template and register it in the index.

## Invocation

`/adr <short title>` — for example `/adr cosmos checkpoint in deploy`.

If no title is given, ask what the decision is. Do not invent one.

## Steps

1. **Confirm it belongs in an ADR.** A future engineer could reasonably
   decide differently and needs to know why. A never-violate rule also goes
   in [`docs/technical/INVARIANTS.md`](../../docs/technical/INVARIANTS.md) — the ADR is the
   reasoning, the invariant is the rule. Tuning, bug fixes, and trivia do
   not belong here.

2. **Take the next number.** List `docs/technical/adr/` and use the highest existing
   number plus one, zero-padded to four digits. Template `0000` does not
   count. Never reuse or renumber. This repo’s sequence is **independent** of
   sibling projects (LiveKit worker, aqurio-nga-sdk). Cite foreign ADR ids as
   peers; do not mint parallel copies of their numbers here.

3. **Name the file** `NNNN-kebab-case-title.md`.

4. **Copy [`docs/technical/adr/0000-template.md`](../../docs/technical/adr/0000-template.md)**
   and fill:
   - `Status:` — `accepted` | `proposed` | `assumed`
   - `Date:` — today, `YYYY-MM-DD`
   - `Ticket:` — only if the user named one; otherwise `n/a`
   - `Tags:`
   - `Supersedes:` / `Superseded-by:` — omit unless there is a chain

5. **Write Context, Decision, Consequences.** Add Considered Options only
   when real alternatives were weighed. Write from this **LangGraph agent**
   project’s viewpoint.

6. **Handle supersession.** Update the old record’s status and the index row.

7. **Update** [`docs/technical/adr/README.md`](../../docs/technical/adr/README.md) in numeric
   order.

8. **Propagate.** If the decision changes a hard rule, update
   [`docs/technical/INVARIANTS.md`](../../docs/technical/INVARIANTS.md) and any prompt or rule
   that cites the old text.

## Output

State the file created, the number assigned, and every file updated. If the
decision is not ADR-worthy, say so and propose where it should live instead.
