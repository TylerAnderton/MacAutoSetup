---
name: generate-policies-csv
description: >-
  Converts customer host policy JSON files into a List Management upload CSV
  under that host's policies directory. Use when preparing a bulk policy
  upload to List Management from one or more policy JSON files.
---

# Generate policies CSV

JSON to CSV only. Write the CSV next to the source JSON on the **customer
host** (that host's policies directory). Upload and LiveKit attach steps are
in `docs/technical/deployment.md`. GitLab policies must stay in sync with List
Management — see `docs/technical/policy-maintenance.md`. Runtime List
Management list lookups in consumer code (policy or any other LM list) must
use that project's `PolicyLookup` pattern (`docs/technical/design-rules.md`).

## Schema

CSV header row, exactly:

location_name,policy_key_tn,policy_key_loc,policy_subkey,policy,extra

| Column | Meaning |
|---|---|
| location_name | Human location label |
| policy_key_tn | Policy key telephone number for LM |
| policy_key_loc | Location id from the policy (blank only if somehow missing) |
| policy_subkey | Optional subkey; often empty |
| policy | Full policy JSON as one CSV field |
| extra | Optional; often empty |

Inside the policy cell, JSON double quotes are doubled so the field is valid
CSV (the usual spreadsheet export style). The policy JSON in that cell must
be an exact one-to-one match with the source file — do not change any values
when copying JSON into the CSV.

### Example (dummy values)

| location_name | policy_key_tn | policy_key_loc | policy_subkey | policy | extra |
|---|---|---|---|---|---|
| Example Clinic | +15555550100 | 1001 | | `{"policy_name":"example","location_details":{"location_id":"1001","location_name":"Example Clinic"},"faqs":["We are open Monday through Friday."]}` | |

As a CSV line (policy quotes doubled):

```text
location_name,policy_key_tn,policy_key_loc,policy_subkey,policy,extra
Example Clinic,+15555550100,1001,,"{ ""policy_name"": ""example"", ""location_details"": { ""location_id"": ""1001"", ""location_name"": ""Example Clinic"" }, ""faqs"": [ ""We are open Monday through Friday."" ] }",
```

## Steps

1. Confirm you are in a customer host (or the user named the host path) that
   has policy JSON files. Do not invent telephone numbers or location ids.
2. For each selected JSON file, map the LM columns and place the **unchanged**
   policy JSON into the policy cell (CSV-escaped only). Prefer column values
   already on the policy when the user did not supply overrides. Fill
   `policy_key_loc` from the policy's location id field; leave it blank only
   if that field is somehow missing. Do not change header schema or the
   one-row-per-policy cardinality.
3. Write or update a CSV under that same policies directory. Name it for the
   batch the user asked for (for example a QA or prod upload set).
4. Show the user the output path and row count. Do not upload to List
   Management unless they ask.

## Before you call it done

- The CSV opens with the six headers above.
- Each policy cell is a byte-for-byte match to the source JSON after CSV
  unescaping.
- The file sits under the customer's policies directory.
