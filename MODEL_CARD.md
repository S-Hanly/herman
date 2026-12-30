# Model card: Herman (round 2 adapter)

## Summary

Herman is an open foundation model built by Steve, Herman and Stanly.
This repo holds one LoRA adapter on a small base model, the training
and eval code, and the list of public sources. The tuned answers do not
sound like Steve yet. Treat this as a first working round, not a finished model.

## Base model

- `HuggingFaceTB/SmolLM2-360M-Instruct`, 360M parameters, bf16.
- Check the base model's licence on its Hugging Face page before any
  reuse. This card does not restate it.

## Method

- LoRA rank 16, alpha 32, dropout 0.05, on `q_proj`, `k_proj`, `v_proj`, `o_proj`.
- 3,276,800 trainable parameters.
- AdamW, learning rate 2e-4, 5-step warmup, linear decay to 10%.
- 8 chunks per optimizer step, chunk length 128 tokens, one epoch.
- Run on CPU, 1 thread, on a 2-core server. Peak memory 1,127 MB.
- Code: `train/train_lora.py`.

## Data

- Round 2 corpus: 45 public essays and reflections from hanlyhopes.org,
  31,400 words, 43,747 tokens, 341 chunks.
- Every source URL is listed in `data/MANIFEST.md`. The text is not in this repo.
- Steve's public and private writing: round 2 used only the public pages.
  The Hope of Time drafts and other private writing were not in round 2.
  The private text was not used for training in this adapter.
- Not used, ever: health, money, family, Amazon work, Stanly's files, keys.

## Results

- Loss: average 3.73 over the first 5 steps, 3.49 over the last 5. The curve is noisy.
- Eval: `eval/eval_prompts.py` runs 10 prompts, base against tuned, greedy.
  The tuned answers differ from the base by a word or two in most cases.
- Voice: the tuned answers do not sound like Steve. The method and the data are too small for that yet.

## Limits

- Tuned answers are generic and close to the base model.
- 42 optimizer steps on 43,747 tokens is too little to learn a voice.
- Factual answers are not checked. Do not use this model for facts.
- The adapter was trained on the author's own writing. It may repeat phrases from those essays.

## Weights

- `model/adapter/adapter_model.safetensors` is 13.1 MB. It is the round 2 adapter.
- Loss history: `model/adapter/loss.json`.
- Load it with `eval/eval_prompts.py --adapter model/adapter`.

## Next round

- A larger base model and more steps. That needs a GPU or more CPU time.
- More of Steve's writing, which he chooses. Private writing can be used for
  training, but its text never goes in this repo.
