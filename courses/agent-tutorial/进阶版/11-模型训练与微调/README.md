# 11 模型训练与微调

> 面向会调用 LLM API、想理解「模型怎么训练/微调/评估」的开发者。  
> 目标：不是教你从头预训练大模型，而是建立**训练决策、数据、实验、评估、成本与上线**的工程能力。训练是最后手段之一：先 Prompt → RAG → 工具/Agent → 再考虑 SFT/偏好优化。

## 章节地图

| 章 | 标题 | 核心内容 | 实验 / 产出 |
| --- | --- | --- | --- |
| 1 | [预训练、后训练与训练决策](01-预训练后训练与训练决策.md) | 预训练/SFT/RLHF/DPO/ORPO/GRPO 全景；什么时候不该训练 | 30 个失败案例分类：Prompt/RAG/工具/数据/训练 |
| 2 | [数据工程与 Tokenizer](02-数据工程与Tokenizer.md) | 数据卡、清洗/去重/去污染、chat template、loss mask、合成数据风险 | 数据体检：重复率、评测集泄漏、token 长度分布 |
| 3 | [训练基础、显存与分布式](03-训练基础显存与分布式.md) | loss/batch/梯度累积/混合精度/checkpoint；FSDP/DeepSpeed ZeRO/并行；显存与 KV cache 估算 | 跑显存估算脚本；对比 1×4 与 4×1 梯度累积 |
| 4 | [LoRA/QLoRA 与工具链](04-LoRA-QLoRA与工具链.md) | LoRA/QLoRA/PEFT 参数；Transformers/PEFT/TRL/Accelerate/DeepSpeed/vLLM/LLaMA-Factory/Unsloth 选型 | 读/改 LoRA 配置；写 rank/alpha/target_modules 对照实验 |
| 5 | [对齐训练与评估](05-对齐训练与评估.md) | RLHF/PPO、DPO、ORPO、GRPO；奖励作弊；客观评测/LLM-as-judge/人工/安全回归/pass^k | 做 LLM-as-judge 位置偏差审计；写 eval 计划 |
| 6 | [量化推理、成本、许可与落地](06-量化推理成本许可与落地.md) | GPTQ/AWQ/GGUF/INT8/FP8、vLLM/TGI、TTFT/TPOT、GPU/云成本、许可/隐私/安全 | 成本表；量化前后质量/延迟对比方案；上线检查清单 |

## Demo

| Demo | 路径 | 用途 |
| --- | --- | --- |
| 显存估算 | [demo/memory_estimate.py](demo/memory_estimate.py) | 估算 7B 全参/QLoRA 训练状态、KV cache（纯标准库） |
| 数据体检 | [demo/data_audit.py](demo/data_audit.py) | 计算训练集重复率、与评测集 n-gram 重叠、长度分布、类别占比 |
| 训练配置模板 | [demo/training_plan_template.md](demo/training_plan_template.md) | 数据/模型/超参/评估/成本/回滚一页评审 |

> 本机无 GPU、无 PyTorch/Transformers；需要 GPU 的实验以配置、脚本骨架与官方文档链接给出，未实际训练。

## 深入阅读

- **官方文档/课程**：[Hugging Face LLM Course](https://huggingface.co/learn/llm-course)｜[TRL](https://huggingface.co/docs/trl/index)｜[PEFT LoRA](https://huggingface.co/docs/peft/conceptual_guides/lora)｜[Transformers 显存解剖](https://huggingface.co/docs/transformers/main/en/model_memory_anatomy)｜[DeepSpeed ZeRO](https://www.deepspeed.ai/tutorials/zero/)｜[vLLM LoRA](https://docs.vllm.ai/en/latest/features/lora.html)
- **论文**：[LoRA](https://arxiv.org/abs/2106.09685)｜[QLoRA](https://arxiv.org/abs/2305.14314)｜[InstructGPT](https://arxiv.org/abs/2203.02155)｜[DPO](https://arxiv.org/abs/2305.18290)｜[ORPO](https://arxiv.org/abs/2403.07691)｜[DeepSeekMath/GRPO](https://arxiv.org/abs/2402.03300)｜[DeepSeek-R1](https://arxiv.org/abs/2501.12948)｜[Chinchilla](https://arxiv.org/abs/2203.15556)｜[LLM-as-a-Judge](https://arxiv.org/abs/2306.05685)
- **项目**：[PEFT](https://github.com/huggingface/peft)｜[TRL](https://github.com/huggingface/trl)｜[Transformers](https://github.com/huggingface/transformers)｜[Accelerate](https://github.com/huggingface/accelerate)｜[DeepSpeed](https://github.com/microsoft/DeepSpeed)｜[vLLM](https://github.com/vllm-project/vllm)｜[LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory)｜[Unsloth](https://github.com/unslothai/unsloth)
- **评估工具**：[lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness)｜[LightEval](https://github.com/huggingface/lighteval)

## 发散思考

1. 模型「不会某知识」和「格式/风格不对」分别该用 RAG/Prompt 还是微调解决？
2. 数据去重为什么能同时提升训练效率和减少记忆/泄漏？近似去重怎么做？
3. 梯度累积为什么会让长短样本权重失真？`1×4` 与 `4×1` 一定等价吗？
4. LoRA 的 rank/alpha/target_modules 分别控制什么？同时改多个参数怎么归因？
5. QLoRA 省显存但可能损失什么？为什么合并适配器前后要做一致性验证？
6. DPO、ORPO、GRPO 各自的数据/奖励前提是什么？奖励函数有漏洞时会发生什么？
7. LLM-as-judge 有哪些偏差？怎么用交换顺序、rubric、人工校准降低？
8. 一个 0.5B 模型 LoRA 微调后通用能力回退，你怎么评估「灾难性遗忘」？
9. 量化后的模型应该用什么指标评估？只看困惑度为什么会误导？
10. 什么时候应该用 API 而不是自训/自部署？把 GPU、人力、评测、合规算进成本表。

## 完成标准

- 能解释预训练/后训练各阶段和训练决策树；
- 能估算显存/KV cache，选择 LoRA/QLoRA 超参与并行方案；
- 能设计数据体检和评估（含位置偏差、安全回归、pass^k）；
- 能说清量化/推理/成本/许可/隐私的落地取舍。
