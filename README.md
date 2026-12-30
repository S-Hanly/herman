# Herman: an open foundation model built by Steve, Herman and Stanly

Herman is a small language model that learns from Steve's own writing.
The model is the centre of this repo. The agent recipe below it is how
Herman runs itself.

- Model card: [MODEL_CARD.md](MODEL_CARD.md)
- Public data list: [data/MANIFEST.md](data/MANIFEST.md)
- Adapter weights: `model/adapter/` (LoRA, 13.1 MB)

## Train, run and test

```sh
pip install torch transformers peft
# corpus.jsonl: one {"text": "..."} per line, kept on your machine
python3 train/train_lora.py --corpus corpus.jsonl --out model/adapter
python3 eval/eval_prompts.py --adapter model/adapter --out eval_results.json
```

Run inference with the adapter on the base model:

```python
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import PeftModel
base = "HuggingFaceTB/SmolLM2-360M-Instruct"
tok = AutoTokenizer.from_pretrained(base)
model = PeftModel.from_pretrained(AutoModelForCausalLM.from_pretrained(base), "model/adapter")
```

Status: the tuned answers do not sound like Steve yet. See the model card.

## The agent recipe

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
| `MODEL_CARD.md` | The model card: base, method, data, results, limits. |
| `data/MANIFEST.md` | The public sources by URL, and what private sources were kept out. |
| `train/train_lora.py` | LoRA training on a local JSON Lines corpus. |
| `eval/eval_prompts.py` | The 10 eval prompts, base against tuned. |
| `model/adapter/` | The round 2 LoRA adapter, 13.1 MB. |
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
