# 第 4 章 LoRA、QLoRA 与工具链

> 模块：11-模型训练与微调  
> 预计时间：3 小时

---

## 4.1 线上问题卡片

- 微调后「效果提升」但分不清是数据还是参数；
- 只挂 `q_proj/v_proj` 就说适配充分；
- QLoRA 省了显存，但速度和效果都变差；
- 合并适配器后输出和合并前不一致。

**PEFT 不是「省显存按钮」，而是容量/速度/效果/部署方式的取舍。**

---

## 4.2 LoRA / QLoRA

LoRA 冻结原权重，学习低秩增量：

```
Wx + (alpha/r) · BAx
```

- B 初始化为 0，训练起点与原模型一致；
- PEFT 参数：`r`、`lora_alpha`、`target_modules`、`lora_dropout`、`bias`、`task_type`；
- `all-linear` 适配大量线性层；具体模块要按模型结构核对；
- rank 控制容量，alpha 控制缩放；同时改多个参数无法归因；
- QLoRA：基座 4-bit NF4 + 双量化 + 分页优化器，只训练 LoRA 适配器；
- `merge_and_unload()` 可合并适配器便于部署，但合并后不能动态切适配器；
- 合并前后要做 logits/输出一致性验证。

常见坑：只挂 q/v；rank 过高/epoch 过多过拟合；基座/分词器版本不匹配；把 QLoRA 当无损压缩；想注入新知识却用 LoRA。

---

## 4.3 工具链选型

| 工具 | 定位 |
| --- | --- |
| Transformers | 模型/tokenizer/Trainer |
| PEFT | LoRA/QLoRA 等适配器 |
| TRL | SFT/DPO/ORPO/GRPO 等 Trainer |
| Accelerate | 启动、设备放置、FSDP/DeepSpeed 配置 |
| DeepSpeed | ZeRO/offload |
| Megatron-LM | 超大规模预训练并行 |
| vLLM / TGI | 推理服务、PagedAttention、多 LoRA |
| LLaMA-Factory / Axolotl | 配置驱动训练 |
| Unsloth | LoRA/QLoRA 优化内核（收益按自己环境复测） |

选型顺序：单机小模型 → Transformers + PEFT + TRL；多卡 → Accelerate/FSDP/ZeRO；预训练/超大模型 → Megatron；服务 → vLLM。

注意：不同框架对 chat template/loss mask/packing/有效 batch 处理不同，直接比较 loss 无意义。

---

## 4.4 动手实验（需要 GPU 时可选）

1. 0.5B 指令模型 + 500-1000 条数据，对比 `r=4/16/64`、`q/v` vs `all-linear`；
2. 记录可训练参数占比、峰值显存、dev 指标、通用回归；
3. QLoRA：4-bit 基座 + LoRA，对比显存/吞吐/质量；
4. 合并适配器，对比合并前后 logits 最大差异与抽检输出；
5. 用同一数据分别跑 PEFT+Trainer 与 TRL SFT，对比每步有效 token 数/被 mask 比例。

无 GPU 时：读配置、写实验计划、跑 `memory_estimate.py`。

---

## 4.5 深入阅读

- [PEFT LoRA 指南](https://huggingface.co/docs/peft/conceptual_guides/lora)｜[TRL](https://huggingface.co/docs/trl/index)｜[Transformers](https://huggingface.co/docs/transformers/index)
- [LoRA 论文](https://arxiv.org/abs/2106.09685)｜[QLoRA 论文](https://arxiv.org/abs/2305.14314)
- [PEFT GitHub](https://github.com/huggingface/peft)｜[TRL GitHub](https://github.com/huggingface/trl)｜[LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory)｜[Unsloth](https://github.com/unslothai/unsloth)｜[vLLM LoRA](https://docs.vllm.ai/en/latest/features/lora.html)

---

## 4.6 发散思考

1. LoRA 的 rank 和 alpha 分别控制什么？如何做消融？
2. 为什么只挂 q/v 可能不够？怎么决定 target modules？
3. QLoRA 省显存的代价是什么？什么时候不该用？
4. 合并适配器和动态加载适配器，部署上怎么选？
5. 为什么「合并前后输出有差异」可能是正常的？如何验收？
6. 什么时候 LoRA 不够，需要全参微调/继续预训练？
7. 多个适配器（多任务/多租户）怎么管理基座版本与路由？

---

## 本章小结

- LoRA/QLoRA 原理与参数；容量/速度/效果取舍；
- PEFT/TRL/Accelerate/DeepSpeed/vLLM 分工；
- 合并、部署、版本与验收。
