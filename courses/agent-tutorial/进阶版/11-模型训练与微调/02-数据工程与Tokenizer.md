# 第 2 章 数据工程与 Tokenizer

> 模块：11-模型训练与微调  
> 预计时间：2.5 小时  
> 配套 demo：[demo/data_audit.py](demo/data_audit.py)

---

## 2.1 线上问题卡片

模型微调后评测分数很高，上线却答非所问：

- 训练集和评测集有大量近似重复（改写/同源）；
- 训练 prompt 没有 mask，模型学成「复述问题」；
- 模板和推理时的 chat template 不一致；
- 合成数据未经审查，错误被放大。

**数据质量决定训练上限。**

---

## 2.2 数据管线

```
采集/生成 → 格式统一 → 清洗/质量过滤 → 精确/近似去重 → 去污染 → 配比 → Tokenize → 数据卡
```

- 数据卡：来源、许可证、采集时间、处理版本、样本数、类别分布、PII/秘密扫描；
- 去重：精确哈希 + 近似（MinHash/SimHash/embedding）；
- 去污染：训练集与评测集做 n-gram/语义重叠检查；
- 配比：领域/任务/难度/长度；避免单一模板过采样；
- 合成数据：记录教师模型、生成提示、过滤规则、人工抽检；递归合成会损失多样性/导致模型坍塌。

---

## 2.3 SFT 数据格式与 Loss Mask

常见格式：`messages` 列表（system/user/assistant），或偏好数据 `prompt/chosen/rejected`。

要点：

- 必须与推理时的 chat template 完全一致；
- 只在 assistant 回答 token 上算 loss（mask 掉 prompt）；否则模型学复述问题；
- 结尾要有 EOS；注意 padding label=-100；
- packing 时确保 position id 与跨样本注意力隔离正确；
- 长度分布关注 p50/p95/p99，过长截断要有策略。

---

## 2.4 动手实验

运行 `python3 demo/data_audit.py`：

1. 计算精确重复率、近似重复率（简化 n-gram）、与评测集重叠；
2. 输出长度分布、类别占比、可疑泄漏样本；
3. 修改数据生成/过滤规则，重新体检；
4. 检查 `chat template`：手动 tokenize 一条样本，确认 prompt 部分被 mask。

---

## 2.5 深入阅读

- [TRL 数据/格式](https://huggingface.co/docs/trl/index)｜[Transformers Tokenizer](https://huggingface.co/docs/transformers/main/en/tokenizer_summary)
- [FineWeb](https://arxiv.org/abs/2406.17557)｜[RefinedWeb](https://arxiv.org/abs/2306.01116)｜[Training Data Deduplication](https://arxiv.org/abs/2107.06499)｜[Model Collapse](https://www.nature.com/articles/s41586-024-07566-y)

---

## 2.6 发散思考

1. 为什么去重能同时提升训练效率和减少记忆/泄漏？
2. 近似去重和语义去重怎么选？阈值如何评估？
3. 训练模板与推理模板不一致会发生什么？怎么测？
4. Loss mask 错了怎么定位？看哪些 token？
5. 合成数据什么时候有效、什么时候有害？如何审计？
6. 不同类别样本量差异巨大时怎么配比？过采样会带来什么？

---

## 本章小结

- 数据卡 + 清洗/去重/去污染/配比；
- chat template 与 loss mask 必须与推理一致；
- 合成数据要验证，评估集不能泄漏。
