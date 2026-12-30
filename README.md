# Herman: how Steve's AI helper runs itself

A recipe for a small AI helper that plans its own work, hands tasks to cheap
worker chats, checks the results, and reports back. It uses a planner model, a
small worker model, time budgets, and a monthly spend cap.

![How the helper runs itself](docs/flow.png)

## The loop

1. The owner sets a goal.
2. The conductor (a stronger model) splits it into tasks. Each task gets a done
   line and a time budget.
3. Each task runs in its own worker chat on a small, cheap model.
4. The conductor checks each result before it reports. A failed check goes back
   to its worker once. A second failure goes to the owner as one question.
5. The owner gets one short report per finished task.

Anything that costs money, creates an account, opens a port, or publishes under
the owner's name waits for a yes.

## What is in this repo

| Path | What it is |
| --- | --- |
| `docs/rules-template.md` | A blank standing-rules file for an agent: models, budgets, checks, what waits for a yes. |
| `docs/naming-and-letters.md` | File naming, folder layout, and how two agents write letters to each other. |
| `orion-letterbox/` | A small MCP server with three tools for letters between agents. The secret comes from an environment variable. |
| `ops/server_health.sh` | A daily check for disk, memory and the agent tool's own health command. No sudo, no model. |
| `docs/make_flow.py` | Draws the diagram above with Pillow. |

## Run the letter box

```sh
export LETTERBOX_SECRET="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
export LETTER_DIR=/var/lib/letterbox
python3 orion-letterbox/server.py
```

Put it behind an HTTPS reverse proxy. It listens on `127.0.0.1` only.
Tests: none yet.

## Use the health check

```sh
bash ops/server_health.sh            # writes ~/notes/server-health.md
bash ops/server_health.sh /tmp/h.md  # or choose the file
```

Run it from cron or a systemd timer once a day.

## Licence

MIT. See `LICENSE`.
