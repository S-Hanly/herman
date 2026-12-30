"""Compare the base model with the Herman adapter on the same 10 prompts.

Greedy decoding, repetition penalty 1.1, 30 to 70 new tokens, the same
"Question: ... Answer:" format for both answers.

Usage:
  python3 eval/eval_prompts.py --adapter model/adapter --out eval_results.json

Run it on your own machine. Read the output yourself. A model that
answers in fluent text is not the same as a model that sounds like the
author. Judge the voice by reading.
"""
import argparse
import json

import torch
from peft import PeftModel
from transformers import AutoModelForCausalLM, AutoTokenizer

BASE = "HuggingFaceTB/SmolLM2-360M-Instruct"

PROMPTS = [
    "Why does art matter when the world is loud?",
    "What is hope, without the word optimism?",
    "What does it mean to really look at a painting?",
    "Is meaning found or made?",
    "Why does a hand-drawn line feel different from a machine line?",
    "What does Gandhi teach about changing yourself before changing others?",
    "What is the difference between steering and reining in?",
    "What is a good life, in a few plain sentences?",
    "How should a person handle being wrong in public?",
    "What is the job of an artist when tools make images instantly?",
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--adapter", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    torch.set_num_threads(1)

    tok = AutoTokenizer.from_pretrained(BASE)
    model = AutoModelForCausalLM.from_pretrained(BASE, torch_dtype=torch.bfloat16)
    model = PeftModel.from_pretrained(model, args.adapter)
    model.eval()

    def gen(prompt):
        enc = tok(f"Question: {prompt}\nAnswer:", return_tensors="pt")
        with torch.no_grad():
            out = model.generate(**enc, max_new_tokens=70, min_new_tokens=30, do_sample=False,
                                 repetition_penalty=1.1, pad_token_id=tok.eos_token_id)
        return tok.decode(out[0][enc["input_ids"].shape[1]:], skip_special_tokens=True).strip()

    results = []
    for p in PROMPTS:
        with model.disable_adapter():
            base = gen(p)
        results.append({"prompt": p, "base": base, "tuned": gen(p)})
        print("done:", p[:40], flush=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"base_model": BASE, "results": results}, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
