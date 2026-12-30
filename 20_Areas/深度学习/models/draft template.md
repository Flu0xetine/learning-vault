
---
aliases:
  - Simple Framework for Contrastive Learning
type: model
year: 2020
status: learning
---

# SimCLR

论文：A Simple Framework for Contrastive Learning
of Visual Representations

## 1. 一句话概括

通过同一图片的不同增强视图构造正样本，
使用 Batch 内其他样本作为负样本，
完成实例级自监督对比学习。

## 2. 方法定位

| 维度 | 所属类型 |
|---|---|
| 学习目的 | [[表示学习]] |
| 监督范式 | [[自监督学习]] |
| 学习机制 | [[对比学习]] |
| 代理任务 | [[实例判别]] |
| 损失函数 | [[InfoNCE#NT-Xent]] |
| 样本构造 | [[正负样本构造]] |

## 3. Motivation

已有方法解决了什么问题？
SimCLR 希望简化或改进什么？

## 4. Architecture

- Data Augmentation
- Encoder
- Projection Head
- Contrastive Loss

## 5. Data Flow

记录关键 Tensor Shape 与数据流。

## 6. Training Objective

引用 [[InfoNCE]]，解释 SimCLR 使用的具体形式。

## 7. Key Findings

- 数据增强组合
- Projection Head
- Batch Size
- Temperature

## 8. Limitations

- [[正负样本构造#假负样本]]
- 大 Batch 的计算成本
- 数据增强依赖

## 9. Related Models

- [[MoCo]]
- [[BYOL]]
- [[SimSiam]]
- [[CLIP]]

## 10. Implementation

- [[InfoNCE 实现]]
- [[SimCLR 实现]]

## 11. My Thoughts

哪些设计可以迁移到其他任务？
哪些结论需要进一步验证？

## References