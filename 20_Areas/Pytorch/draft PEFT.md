# 1.1 什么是 PEFT？

PEFT 的全称为：

**Parameter-Efficient Fine-Tuning（参数高效微调）**

这里需要区分 PEFT 的两个含义。

|含义|解释|
|---|---|
|PEFT 技术|一类通过训练少量参数实现模型微调的方法|
|PEFT 库|Hugging Face 开发的用于实现这些微调方法的 Python 库|
# PEFT 库：参数高效微调的通用机制

> **适用范围**：HuggingFace PEFT 库本身——它如何改造模型、管理适配器、保存/加载/切换/合并。本文以 LoRA 作为贯穿示例，但讲的是跨方法通用的机制；LoRA 专属的数学与实现见《LoRA 原理与实现》。
>
> **前置阅读**：《查看与修改模型》（模块遍历、替换、冻结、参数查看）、《HF 模型加载》（架构/配置/权重、`from_pretrained`）。
>
> **不覆盖**：其他微调方法（Prompt Tuning、Prefix Tuning、IA³、AdaLoRA）的数学原理；具体任务的数据准备与训练循环。

---

## 目录

1. 什么是 PEFT：技术族与库
2. 为什么需要 PEFT：三种微调范式的成本对比
3. 技术栈分工：PyTorch / Transformers / PEFT
4. 三个核心对象：Config、`get_peft_model`、`PeftModel`
5. 完整生命周期
6. 通用配置概念：`target_modules` 与 `modules_to_save`
7. 适配器（Adapter）与多适配器管理
8. 保存与加载：配置驱动的架构恢复
9. 合并与卸载
10. 改造后的模型仍然是 PyTorch 模型
11. 两种使用入口：PEFT 库 API 与 Transformers 内置方法
12. 常见坑与排查
13. 自检清单
14. 最小示例

---

## 1. 什么是 PEFT：技术族与库

PEFT 有两层含义，初学容易混淆：

| 含义 | 解释 | 类比 |
| --- | --- | --- |
| **PEFT 技术** | 一类只训练少量额外参数即可微调模型的方法统称 | "深度学习"是一类技术 |
| **PEFT 库** | HuggingFace 提供的 Python 库，统一实现并管理这些方法 | "PyTorch"是实现技术的框架 |

库内支持的常见方法（本文不展开原理）：

| 方法 | 基本思想 |
| --- | --- |
| LoRA | 在原权重旁添加可训练的低秩矩阵（本篇示例） |
| Prompt Tuning | 在输入端加入可训练的提示向量 |
| Prefix Tuning | 为注意力机制添加可训练前缀 |
| IA³ | 用可训练向量缩放部分中间激活 |
| AdaLoRA | 动态分配不同权重矩阵的低秩预算 |

共同目标：**冻结预训练参数，只训练少量新增参数，完成下游任务适配。**

---

## 2. 为什么需要 PEFT：三种微调范式的成本对比

| 对比项 | 特征提取（冻结+换头） | 全参数微调 | PEFT（以 LoRA 为例） |
| --- | --- | --- | --- |
| 原始模型参数 | 冻结 | 训练 | 冻结 |
| 新增可训练参数 | 新分类头 | 视任务而定 | 低秩矩阵等少量参数 |
| 调整内部特征表示 | 不直接调整 | 可以 | 可以（通过旁路参数） |
| 可训练参数量 | 很少 | 很多 | 较少 |
| 训练显存需求 | 低 | 高 | 相对较低 |
| 多任务权重管理 | 方便 | 成本高 | 方便（一份基础模型 + 多适配器） |

### 2.1 全参数微调的显存从哪来

以 70 亿参数、FP32、标准 AdamW 为例，粗略估算：

| 占用项 | 显存（每参数 4 字节 × 份数） |
| --- | --- |
| 模型参数 | 1 份 |
| 参数梯度 | 1 份 |
| Adam 一阶动量 | 1 份 |
| Adam 二阶动量 | 1 份 |
| 合计 | 约 4 份参数大小 |

这还没算前向传播保存的激活值。PEFT 只让少量新增参数进入优化器，因此**梯度和优化器状态的占用大幅下降**。

### 2.2 PEFT 省什么、不省什么

- **省**：可训练参数、梯度、优化器动量/方差状态、新增权重的存储与传输成本。
- **不省**：基础模型权重仍要完整加载；前向计算和大部分激活值仍需保留。

所以"可训练参数减少 99%"不等于训练时间和显存占用也减少 99%。

---

## 3. 技术栈分工：PyTorch / Transformers / PEFT

一段典型代码同时用到三个库：

```python
import torch
from transformers import CLIPModel
from peft import LoraConfig, get_peft_model

model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")   # Transformers
config = LoraConfig(r=8, lora_alpha=16, target_modules=["q_proj", "v_proj"])  # PEFT 配置
model = get_peft_model(model, config)                               # PEFT 改造
optimizer = torch.optim.AdamW(                                      # PyTorch
    [p for p in model.parameters() if p.requires_grad], lr=1e-4
)
```

| 库 | 职责 |
| --- | --- |
| PyTorch | 张量运算、模型定义、自动求导、参数更新 |
| Transformers | 提供预训练模型架构、权重与预处理工具 |
| PEFT | 改造预训练模型、管理可训练参数与适配器 |
| Datasets / Accelerate（可选） | 数据加载处理；设备与分布式训练简化 |

一个重要事实：**PEFT 也可以用于自己编写的 PyTorch 模型**，不依赖 Transformers。前提是模型包含 PEFT 支持改造的模块类型（如 `nn.Linear`）。

```python
class MyModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.layer1 = nn.Linear(100, 64)
        self.layer2 = nn.Linear(64, 10)

    def forward(self, x):
        return self.layer2(self.layer1(x))

model = MyModel()
config = LoraConfig(r=4, lora_alpha=8, target_modules=["layer1", "layer2"])
model = get_peft_model(model, config)
```

---

## 4. 三个核心对象：Config、`get_peft_model`、`PeftModel`

```python
from peft import LoraConfig, get_peft_model, PeftModel
```

| 对象 | 类型 | 作用 |
| --- | --- | --- |
| `LoraConfig`（各方法有对应 Config） | 类 | **描述**如何改造模型：选哪些层、秩多大、缩放多少等 |
| `get_peft_model` | 函数 | 根据配置**执行改造**：查找目标模块、注入适配器、设置冻结状态、返回包装模型 |
| `PeftModel` | 类 | **管理**改造后的模型：查看参数、保存/加载、切换/禁用/合并适配器 |

分工关系：

```text
base_model（原始模型）
        │
        ├── config（改造方案，此时模型尚未变化）
        │
        ▼
   get_peft_model(base_model, config)
        │
        ▼
   PeftModel（改造后的模型 + 适配器管理能力）
```

两个易忽略的点：

1. **创建 Config 不改变模型**。`config = LoraConfig(...)` 只是生成一个配置对象，真正的改造发生在 `get_peft_model` 调用时。
2. **`get_peft_model` 通常原地修改传入的模型**。传入的 `base_model` 变量不再是一份未改造的备份。

---

## 5. 完整生命周期

```text
加载基础模型（from_pretrained 或自定义模型）
        │
        ▼
Config 定义改造方案
        │
        ▼
get_peft_model 注入适配器、冻结原参数
        │
        ▼
PyTorch 正常训练（zero_grad / forward / backward / step）
        │
        ▼
save_pretrained 保存适配器（配置 + 权重）
        │
        ├──► PeftModel.from_pretrained 恢复架构并加载权重
        │            ├── 继续训练（is_trainable=True）
        │            ├── 直接推理（is_trainable=False）
        │            └── merge_and_unload 合并后部署
```

代码骨架：

```python
# 1. 基础模型
base_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")

# 2. 配置
config = LoraConfig(
    r=8,
    lora_alpha=16,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.0,
    bias="none",
)

# 3. 改造
model = get_peft_model(base_model, config)

# 4. 查看可训练参数
model.print_trainable_parameters()

# 5. 普通 PyTorch 训练（循环见第 10 节与 LoRA 文档）
optimizer = torch.optim.AdamW(
    [p for p in model.parameters() if p.requires_grad], lr=1e-4
)

# 6. 保存适配器
model.save_pretrained("./clip_adapter")

# 7. 重新加载
base = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
model = PeftModel.from_pretrained(base, "./clip_adapter")
```

---

## 6. 通用配置概念：`target_modules` 与 `modules_to_save`

### 6.1 `target_modules`：选择被改造的模块

支持三种传参形态，匹配行为不同：

| 形态 | 示例 | 匹配规则 | 适用场景 |
| --- | --- | --- | --- |
| 叶子名称列表 | `["q_proj", "v_proj"]` | 模块完整路径**后缀**匹配；所有编码器中同名层都会命中 | 改造全模型同类层 |
| 正则字符串 | `r"vision_model\..*self_attn\.(q_proj\|v_proj)"` | 对完整模块名做 `re.fullmatch` 整串匹配 | 限定某个编码器/某些层 |
| 完整路径列表 | `["model.layers.0.self_attn.q_proj"]` | 同样按后缀匹配；路径唯一时只命中该层，多模态重名结构下需谨慎 | 手工指定少量层 |

注意：

- 列表形态是**后缀匹配**，跨编码器的重名层会同时命中（例如 CLIP 图像编码器和文本编码器的 `q_proj`）。
- 要排除某个结构，用正则字符串整串匹配。
- 改造结果可以用 `model.targeted_module_names`（实际被改造的模块名）核对是否符合预期。

### 6.2 `modules_to_save`：适配器之外需要全量训练的层

有些层不属于低秩旁路，但需要整体更新（例如分类任务新接的 `lm_head`、分类头）。`modules_to_save` 指定这些层**全参数训练**，并随适配器一起保存：

```python
config = LoraConfig(
    modules_to_save=["lm_head"],
    ...
)
```

### 6.3 方法专属参数

`r`、`lora_alpha`、`lora_dropout`、`bias` 等是 LoRA 专属参数，含义与取值建议见《LoRA 原理与实现》。其他方法有各自的 Config 参数，不在本文展开。

---

## 7. 适配器（Adapter）与多适配器管理

### 7.1 什么是适配器

在 PEFT 语境中，**适配器**指一组附加在基础模型上、面向特定任务的微调参数及其配置。一个基础模型可以挂多个适配器，按任务切换。

```text
共享基础模型（冻结的预训练权重）
├── 适配器 A（医学任务）
├── 适配器 B（遥感任务）
└── 适配器 C（工业缺陷任务）
```

### 7.2 多适配器常用方法

| 方法 | 作用 |
| --- | --- |
| `model.load_adapter("./adapter_dir", adapter_name="medical")` | 加载一组适配器并命名 |
| `model.set_adapter("medical")` | 激活指定适配器；其余保留在内存中但停用 |
| `model.disable_adapter()` | 上下文管理器，临时停用全部适配器，使用基础模型推理 |
| `model.delete_adapter("medical")` | 从内存中删除一组适配器 |

```python
model.load_adapter("./animal_adapter", adapter_name="animal")
model.load_adapter("./medical_adapter", adapter_name="medical")

model.set_adapter("animal")      # 用动物适配器推理
model.set_adapter("medical")     # 切换到医学适配器

with model.disable_adapter():
    outputs_base = model(**inputs)   # 临时回到基础模型
# 退出上下文后自动恢复当前适配器
```

---

## 8. 保存与加载：配置驱动的架构恢复

### 8.1 保存内容

```python
model.save_pretrained("./clip_adapter")
```

目录通常包含：

| 文件 | 内容 |
| --- | --- |
| `adapter_config.json` | 微调方法、目标模块、秩、缩放等配置 |
| `adapter_model.safetensors` | 适配器权重（以及 `modules_to_save` 层的权重） |
| `README.md` | 模型说明（部分版本生成） |

### 8.2 加载时如何恢复新架构

加载步骤：

```python
base_model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
model = PeftModel.from_pretrained(base_model, "./clip_adapter")
```

原理上等价于：

1. 读取 `adapter_config.json`，知道用的是哪种方法、改造哪些层、秩多大；
2. 按配置在基础模型上重建适配器结构；
3. 把适配器权重灌入对应参数。

也就是说，**PEFT 加载时同样需要恢复改造后的架构，只是根据配置自动完成了**，不需要手写 `get_peft_model` 流程。

### 8.3 继续训练还是直接推理

```python
# 直接推理（默认）
model = PeftModel.from_pretrained(base_model, "./clip_adapter")

# 继续训练
model = PeftModel.from_pretrained(base_model, "./clip_adapter", is_trainable=True)
```

### 8.4 保存策略的位置

本文只讲 PEFT 适配器这一种保存方式。完整的三种保存策略（完整权重 / 仅适配器 / 合并后保存）及其架构匹配原则，见"保存与加载"专题文档；核心原则：**加载权重时，模型参数结构必须与待加载权重匹配。**

---

## 9. 合并与卸载

训练完成后，部分方法（如 LoRA、IA³）可以把适配器参数融合回基础权重，并移除适配器分支：

```python
model.eval()
merged_model = model.merge_and_unload()
merged_model.save_pretrained("./clip_merged")
```

| 对比项 | 保留独立适配器 | 合并后模型 |
| --- | --- | --- |
| 权重组成 | 基础权重 + 适配器参数 | 融合后的单一权重 |
| 推理额外分支 | 有 | 无 |
| 切换多适配器 | 方便 | 不方便 |
| 继续微调适配器 | 方便 | 需重新添加适配器 |
| 分享权重 | 只传小文件 | 需传完整模型 |
| 部署复杂度 | 相对高 | 低，无需 PEFT 支持 |

要点：

- 合并后两者在推理数学上等价（关闭 Dropout、`eval` 状态下），实际计算可能有浮点误差。
- 合并会直接修改基础权重，通常只能合并一次；合并后应使用返回的普通模型。
- 并非所有 PEFT 方法都支持合并，使用前确认对应方法文档。

---

## 10. 改造后的模型仍然是 PyTorch 模型

PEFT 没有另造一套训练机制：

- 新增参数仍然是 `nn.Parameter`；
- 自动求导、损失函数、优化器机制完全不变；
- 训练代码与普通 PyTorch 模型一致：`zero_grad → forward → backward → step`。

```python
model.train()
optimizer.zero_grad()
outputs = model(**inputs)
loss = outputs.loss
loss.backward()
optimizer.step()
```

查看可训练参数：

```python
model.print_trainable_parameters()
# trainable params: 294,912 || all params: 151,572,225 || trainable%: 0.1946
```

也可以用原生 PyTorch 方式核对：

```python
for name, param in model.named_parameters():
    if param.requires_grad:
        print(name, tuple(param.shape))
```

**包装后的参数路径**：`PeftModel` 是一层包装，原始模型位于 `model.base_model.model` 下，调试时按这个层级取模块：

```python
print(model.base_model.model.vision_model.encoder.layers[0].self_attn.q_proj)
```

---

## 11. 两种使用入口：PEFT 库 API 与 Transformers 内置方法

### 11.1 PEFT 库经典 API（本文主线）

```python
from peft import LoraConfig, get_peft_model, PeftModel

model = get_peft_model(base_model, config)
# 保存 / 加载 / 多适配器管理都通过 PeftModel 完成
```

### 11.2 Transformers 内置集成

`PreTrainedModel` 通过 `PeftAdapterMixin` 内置了适配器方法，非提示类方法（LoRA、IA³、AdaLoRA）可以不包一层 `PeftModel` 直接操作：

```python
model = AutoModelForCausalLM.from_pretrained("google/gemma-2-2b")
model.add_adapter(lora_config, adapter_name="my_adapter")
```

| 对比 | PEFT 库 API | Transformers 内置 |
| --- | --- | --- |
| 包装方式 | 返回 `PeftModel` | 直接在原模型上添加适配器 |
| 适用方法 | 全部方法（含提示类） | 非提示类方法 |
| 学习与记忆成本 | 统一一套 `get_peft_model` / `PeftModel` 接口 | 模型对象直接调用方法 |

两条入口底层使用的是同一套 PEFT 机制；学习阶段建议先掌握经典 API。

---

## 12. 常见坑与排查

| 现象 / 报错 | 原因 | 处理 |
| --- | --- | --- |
| 配置写完模型毫无变化 | 只创建了 Config，没调用 `get_peft_model` | 执行改造函数后再查看参数 |
| 原本想只改视觉编码器，文本编码器也被加了适配器 | 列表后缀匹配命中了重名层 | 改用正则字符串整串匹配 |
| `targeted_module_names` 为空 | 层名/类型不匹配，或模型无对应模块 | 先用《查看与修改模型》的方法列出全部模块名核对 |
| 优化器仍在更新基础权重 | 没过滤 `requires_grad`，或改造后又全局冻结/解冻 | 优化器只收 `requires_grad=True` 的参数 |
| 加载后参数路径找不到 | 按原始模型层级取值，忽略了包装层 | 经 `base_model.model.xxx` 层级访问 |
| 私有/自定义模型改造失败 | 模型模块类型不在 PEFT 支持范围 | 确认目标层是否为支持的模块类型 |
| 保存后重新加载仍缺层 | 只保存了适配器权重，基础模型未加载 | 先 `from_pretrained` 基础模型，再挂适配器 |
| 多适配器下偏置报错 | 多适配器且 `bias` 非 `"none"` 时受限 | 多适配器统一设 `bias="none"` |

---

## 13. 自检清单

读完应能回答：

1. PEFT 作为"技术"和作为"库"分别指什么？
2. Config、`get_peft_model`、`PeftModel` 各自负责什么？创建 Config 会改变模型吗？
3. `target_modules` 列表形态和正则字符串形态的匹配规则有何不同？
4. `modules_to_save` 与适配器低秩参数有什么区别？
5. 加载适配器时，PEFT 如何知道要重建什么架构？
6. 合并适配器解决了什么问题，又失去了什么能力？
7. 为什么说 PEFT 改造后的模型仍然是 PyTorch 模型？

---

## 14. 最小示例

```python
import torch
from torch import nn
from peft import LoraConfig, get_peft_model, PeftModel


class ToyMLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.fc1 = nn.Linear(8, 16)
        self.fc2 = nn.Linear(16, 4)

    def forward(self, x):
        return self.fc2(self.fc1(x))


# 1. 基础模型
model = ToyMLP()

# 2. 定义配置（此时模型未变）
config = LoraConfig(
    r=4,
    lora_alpha=8,
    target_modules=["fc1", "fc2"],
    lora_dropout=0.0,
    bias="none",
)

# 3. 注入适配器
model = get_peft_model(model, config)

# 4. 查看可训练参数
model.print_trainable_parameters()

# 5. 保存适配器
model.save_pretrained("./toy_adapter")

# 6. 重建基础模型并加载适配器
base = ToyMLP()
model = PeftModel.from_pretrained(base, "./toy_adapter")
model.eval()

# 7. 合并（可选，部署前）
merged = model.merge_and_unload()
print(type(merged).__name__)
```
