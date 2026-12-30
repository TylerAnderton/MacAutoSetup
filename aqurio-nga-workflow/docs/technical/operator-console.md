# Operator console

Live consoles:

- QA: https://console-qa.aqurio.com/
- Production: https://console-prod.aqurio.com/

## TN group naming

Telephone number (TN) groups encode **environment** and **direction**. Graph
agent selection and policy attachment are **usually configured at the TN group
level** so every number in the group shares the same agent graph and policy
set.

| Pattern | Meaning |
|---|---|
| `dev_ib` / `dev_ob` | Development inbound / outbound |
| `uat_ib` / `uat_ob` | UAT inbound / outbound |
| `qa_ib` / `qa_ob` | QA inbound / outbound |
| `prod_ib` / `prod_ob` | Production inbound / outbound |

## Numbers, customers, and LiveKit

**Default:** customer records, DIDs, and LiveKit routing belong on **production**
LiveKit and are managed through the **production** operator console.

Attach a customer (or any of that customer’s numbers) to **QA** LiveKit and
manage them in the QA console **only** when that customer specifically requires
a LiveKit feature that exists only in QA. That is the exception, not the
day-to-day path.

## Graph Agent and Policy settings (TN group)

The main TN group settings to adjust when connecting a graph are **Graph
Agent** and **Policy**. Shapes below; substitute consumer-specific values.

### Graph Agent

`agent_id` must match the `agent_id` in the consumer's `app_config.py`. The
`url` is the Function App domain from Azure (QA resource group for
`develop` / `staging` Function Apps; PROD resource group for `main`).

```json
{
  "mode": "url",
  "mode_arguments": {
    "agent_id": "agent_name",
    "auth": {
      "mode": "session-token",
      "settings": {}
    },
    "url": "https://func-aqurio-nga-<consumer_name>-<env>-eastus2.azurewebsites.net"
  }
}
```

### Policy

`list_id` comes from List Management. `policy_key_tn` uses the LiveKit SIP
to-number placeholder as shown.

```json
{
  "policy_mode": "lmv2?lmv2env=prod&list_id=<list_id>&policy_key_tn=<<LK_SIP_TO_NUM>>"
}
```

For the full engineer deploy-and-connect procedure, see
[`deployment.md`](deployment.md). Policy git ↔ LM rules:
[`policy-maintenance.md`](policy-maintenance.md). Consumer annex may name
deploy jobs and inventory.
