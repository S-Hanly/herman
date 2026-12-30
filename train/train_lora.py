"""Train the Herman LoRA adapter on a local text corpus.

Base: HuggingFaceTB/SmolLM2-360M-Instruct, bf16, CPU is enough.
Method: LoRA r16, alpha 32, dropout 0.05 on q_proj, k_proj, v_proj, o_proj.
AdamW, lr 2e-4, 5-step warmup, linear decay, 8 chunks per optimizer step,
sequence length 128, one epoch, shuffled with a fixed seed.

Usage:
  python3 train/train_lora.py --corpus my_corpus.jsonl --out out/adapter

The corpus is JSON Lines, one {"text": "..."} per line. Keep the corpus
on your own machine. Do not commit it.

shortcut: no checkpoint resume and no memory guard; a run that is killed
must start again. Add checkpoints when a run needs more than a few minutes
on a small server.
"""
import argparse
import json
import random
import re

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE = "HuggingFaceTB/SmolLM2-360M-Instruct"
SEQ, ACCUM, LR, WARM = 128, 8, 2e-4, 5


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--corpus", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    torch.set_num_threads(1)
    torch.manual_seed(0)

    tok = AutoTokenizer.from_pretrained(BASE)
    ids = []
    for line in open(args.corpus, encoding="utf-8"):
        text = re.sub(r"\s+", " ", json.loads(line)["text"]).strip()
        ids += tok(text, add_special_tokens=False)["input_ids"] + [tok.eos_token_id]
    chunks = [ids[i:i + SEQ] for i in range(0, len(ids) - SEQ + 1, SEQ)]
    order = list(range(len(chunks)))
    random.Random(0).shuffle(order)
    print("tokens", len(ids), "chunks", len(chunks), flush=True)

    model = AutoModelForCausalLM.from_pretrained(BASE, torch_dtype=torch.bfloat16)
    cfg = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
                     target_modules=["q_proj", "k_proj", "v_proj", "o_proj"])
    model = get_peft_model(model, cfg)
    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=LR, weight_decay=0.0)
    n_steps = len(chunks) // ACCUM
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt, lambda s: min(1.0, (s + 1) / WARM) * max(0.1, 1 - s / max(1, n_steps)))

    model.train()
    losses, acc = [], 0.0
    for visit, idx in enumerate(order, start=1):
        x = torch.tensor([chunks[idx]])
        loss = model(input_ids=x, labels=x).loss / ACCUM
        loss.backward()
        acc += loss.item()
        if visit % ACCUM == 0:
            torch.nn.utils.clip_grad_norm_(params, 1.0)
            opt.step()
            sched.step()
            opt.zero_grad()
            losses.append(round(acc, 4))
            acc = 0.0
            print(f"step {len(losses)}/{n_steps} loss {losses[-1]}", flush=True)

    model.save_pretrained(args.out)
    with open(f"{args.out}/loss.json", "w") as f:
        json.dump({"steps": len(losses), "losses": losses}, f, indent=1)
    print("saved", args.out, flush=True)


if __name__ == "__main__":
    main()
