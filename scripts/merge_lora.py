#!/usr/bin/env python3
"""LoRA adaptörünü temel modelle birleştirip vLLM'in okuyabileceği tam model olarak kaydeder.

Kullanım: python scripts/merge_lora.py checkpoints/sft/step_246 checkpoints/sft/merged [temel_model]
Sonra:    python scripts/eval_model.py --run sft_think --mode think --model checkpoints/sft/merged
"""
import sys
from pathlib import Path

import torch
from peft import PeftModel
from transformers import AutoModelForImageTextToText, AutoProcessor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from train_common import MODEL  # noqa: E402

adapter, out = sys.argv[1], sys.argv[2]
base = sys.argv[3] if len(sys.argv) > 3 else MODEL  # ör. SFT'nin üstüne DPO için birleştirilmiş SFT
model = AutoModelForImageTextToText.from_pretrained(base, dtype=torch.bfloat16, device_map="cpu")
model = PeftModel.from_pretrained(model, adapter).merge_and_unload()
model.save_pretrained(out, safe_serialization=True)
AutoProcessor.from_pretrained(base).save_pretrained(out)
print("kaydedildi:", out)
