#!/usr/bin/env python3
"""Rough memory estimate for training/inference (standard library).

Run:
    python3 memory_estimate.py --params-b 7
    python3 memory_estimate.py --params-b 0.5 --layers 24 --kv-heads 8 --head-dim 64 --seq 4096
"""

from __future__ import annotations

import argparse

GIB = 2 ** 30


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--params-b", type=float, default=7.0, help="model parameters in billions")
    p.add_argument("--layers", type=int, default=32)
    p.add_argument("--kv-heads", type=int, default=8)
    p.add_argument("--head-dim", type=int, default=128)
    p.add_argument("--seq", type=int, default=4096)
    p.add_argument("--batch", type=int, default=1)
    p.add_argument("--dtype-bytes", type=int, default=2, help="2 = bf16/fp16, 1 = fp8")
    p.add_argument("--lora-trainable-m", type=float, default=20.0, help="LoRA trainable params in millions")
    args = p.parse_args()

    n = args.params_b * 1e9
    # Full fine-tune, bf16 + Adam: weights 2 + grads 2 + fp32 master 4 + 2x Adam 8 = 16 bytes/param.
    full_gib = n * 16 / GIB
    # LoRA: frozen base (2 bytes/param) + small trainable state (16 bytes/trainable).
    lora_gib = (n * 2 + args.lora_trainable_m * 1e6 * 16) / GIB
    # QLoRA: 4-bit base (~0.5 byte/param) + LoRA state.
    qlora_gib = (n * 0.5 + args.lora_trainable_m * 1e6 * 16) / GIB

    kv_bytes = 2 * args.layers * args.kv_heads * args.head_dim * args.seq * args.batch * args.dtype_bytes
    kv_gib = kv_bytes / GIB
    print(f"Model: {args.params_b:g}B params; layers={args.layers}, kv_heads={args.kv_heads}, head_dim={args.head_dim}")
    print(f"  full fine-tune (bf16+Adam, model states only) ≈ {full_gib:,.1f} GiB (activations extra)")
    print(f"  LoRA (frozen bf16 base + {args.lora_trainable_m:g}M trainable) ≈ {lora_gib:,.1f} GiB (activations extra)")
    print(f"  QLoRA (4-bit base + {args.lora_trainable_m:g}M trainable)      ≈ {qlora_gib:,.1f} GiB (activations extra)")
    print(f"  KV cache (batch={args.batch}, seq={args.seq}, dtype={args.dtype_bytes}B) ≈ {kv_gib:,.3f} GiB")
    print("\nNote: activation memory grows with batch*seq and depends on checkpointing/attention implementation.")
    print("Use this as a first order check, then measure with the real framework on the target GPU.")


if __name__ == "__main__":
    main()
