# HuggingFace 模型加载（Transformers 通用参考）

> **适用范围**：使用 HuggingFace `transformers` 从模型仓库或本地目录加载模型、配置、处理器/分词器，以及理解"架构、配置、权重"三者的关系。本文不涉及训练循环、微调方法与推理部署细节。
>
> **前置要求**：已安装 Python、PyTorch；模型结构的查看与替换方法见《查看与修改模型》。
>
> **版本说明**：本文按 Transformers v5 写法记录（PyTorch 为唯一后端，safetensors 为默认权重格式）。旧版本写法在对应小节标注，遇到弃用警告时按提示替换。
>
> **引用方式**：其他笔记中遇到"模型从哪里下载了什么""`from_pretrained` 做了什么""离线/本地怎么加载""精度和设备怎么指定"等问题时，直接引用本文对应小节。

---

## 目录

1. 三个基本概念：架构、配置、权重
2. 安装与版本确认
3. 两类加载入口：具体模型类与 Auto 类
4. `from_pretrained` 内部执行了什么
5. 仓库里到底下载了哪些文件
6. 常用加载参数速查表
7. 从仓库、本地路径、离线缓存加载
8. 配置对象（config）与空架构实例化
9. 架构与权重的匹配：缺失键 / 多余键
10. 加载 Processor / Tokenizer
11. 设备与精度
12. 保存与重新加载的闭环
13. 常见报错与排查
14. 自检清单
15. 最小可运行示例

---

## 1. 三个基本概念：架构、配置、权重

| 概念 | 决定什么 | 存在哪里 |
| --- | --- | --- |
| **架构（结构）** | 有哪些层、层与层如何连接、`forward` 怎么算 | 模型的 Python 类（如 `CLIPModel`） |
| **配置（config）** | 层数、隐藏维度、注意力头数、词表大小等超参 | `config.json` / `model.config` 对象 |
| **权重（参数）** | 每一层具体的参数数值 | 权重文件（`model.safetensors` 等） |

一句话理解：

> **先用配置确定架构长什么样，再把权重灌进这个架构里。**

加载时三者必须匹配：架构类不对、配置与权重不对应，就会出现缺失键 / 多余键警告，甚至直接报错。

---

## 2. 安装与版本确认

```bash
pip install transformers torch safetensors
```

确认版本：

```python
import transformers
print(transformers.__version__)
```

注意：

- Transformers v5 已移除 TensorFlow / Flax 后端，只支持 PyTorch；教程中看到的 TF 前缀类名可以忽略。
- 权重默认使用 safetensors 格式；旧的 `pytorch_model.bin`（pickle 格式）仍可读取，但新保存优先 safetensors。

---

## 3. 两类加载入口：具体模型类与 Auto 类

### 3.1 具体模型类

知道模型类型时直接导入：

```python
from transformers import CLIPModel, CLIPProcessor

model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
```

### 3.2 Auto 类（按配置自动选择模型类）

| Auto 类 | 适用任务 |
| --- | --- |
| `AutoModel` | 取底层编码器输出（通用表示） |
| `AutoModelForCausalLM` | 自回归语言模型（文本生成） |
| `AutoModelForMaskedLM` | 掩码语言建模 |
| `AutoModelForSeq2SeqLM` | 编码器-解码器（翻译、摘要） |
| `AutoModelForImageClassification` | 图像分类 |
| `AutoTokenizer` | 文本分词器 |
| `AutoProcessor` | 多模态/图文统一处理器（图像+文本） |

```python
from transformers import AutoModel, AutoProcessor

model = AutoModel.from_pretrained("openai/clip-vit-base-patch32")
processor = AutoProcessor.from_pretrained("openai/clip-vit-base-patch32")
```

Auto 类读取 `config.json` 中的 `model_type` 自动匹配对应的 Python 模型类。

---

## 4. `from_pretrained` 内部执行了什么

以 `Model.from_pretrained("org/name")` 为例，大致四步：

1. **解析来源**：参数是仓库 ID 还是本地路径；检查本地缓存，缺文件则从 Hub 下载。
2. **读取配置**：加载 `config.json`，得到超参与模型类型。
3. **实例化架构**：根据配置创建模型对象（空架构，参数为随机初始化或待加载状态）；若仓库包含自定义代码且开启了 `trust_remote_code`，会动态加载仓库内的建模代码。
4. **灌入权重**：读取权重文件，按键名匹配加载到模型参数；对不上的键给出缺失 / 多余警告。

> 训练时熟悉的 `torch.save` / `state_dict` 只保存张量；`from_pretrained` 多做了"根据配置重建架构"这一步。

---

## 5. 仓库里到底下载了哪些文件

以一个图文模型为例，仓库通常包含：

| 文件 | 内容 |
| --- | --- |
| `config.json` | 架构超参、模型类型、默认精度等；**没有它无法重建架构** |
| `model.safetensors` | 完整权重（单文件） |
| `model-00001-of-00002.safetensors` + `model.safetensors.index.json` | 分片权重与分片索引（大模型） |
| `pytorch_model.bin` | 旧版 pickle 权重（部分旧仓库保留） |
| `generation_config.json` | 生成式模型的默认生成参数 |
| `tokenizer.json` / `tokenizer_config.json` / `vocab.json` / `merges.txt` / `special_tokens_map.json` | 分词器文件 |
| `preprocessor_config.json` / `processor_config.json` | 图像/多模态预处理配置 |
| `README.md` | 模型说明卡片 |

要点：

- **模型权重与处理器/分词器文件是分开保存、分开加载的**（见第 10 节）。
- 只下载模型权重文件，不等于能完成文本/图像预处理。

---

## 6. 常用加载参数速查表

| 参数 | 作用 | 备注 |
| --- | --- | --- |
| `pretrained_model_name_or_path` | 仓库 ID 或本地目录路径 | 第一个位置参数 |
| `dtype` | 加载精度；`"auto"` 按 config/权重精度 | 旧名 `torch_dtype` 在 v5 已弃用 |
| `device_map` | 权重放置/分片方案，如 `"auto"` | 常配合 `low_cpu_mem_usage=True` |
| `cache_dir` | 自定义缓存目录 | 覆盖默认缓存位置 |
| `local_files_only` | 只读本地缓存，不联网 | 离线加载时使用 |
| `revision` | 指定分支、标签或 commit hash | 固定版本复现时使用 |
| `trust_remote_code` | 允许执行仓库内自定义 Python 代码 | 仅在信任模型来源时开启 |
| `attn_implementation` | 注意力实现：`eager` / `sdpa` / `flash_attention_2` | 取决于硬件与安装 |
| `low_cpu_mem_usage` | 降低加载过程中的 CPU 峰值内存 | 大模型加载时建议开启 |
| `token` | 访问私有/受限仓库的令牌 | 旧名 `use_auth_token` 已替换 |

示例：

```python
model = AutoModel.from_pretrained(
    "org/name",
    dtype="auto",
    device_map="auto",
    low_cpu_mem_usage=True,
    local_files_only=False,
)
```

---

## 7. 从仓库、本地路径、离线缓存加载

### 7.1 从 Hub 仓库加载

```python
model = CLIPModel.from_pretrained("openai/clip-vit-base-patch32")
```

### 7.2 从本地目录加载

把仓库文件下载到本地后，直接传目录路径：

```python
model = CLIPModel.from_pretrained("./models/clip-vit-base-patch32")
```

目录内必须包含 `config.json` 与权重文件；只有权重没有配置，无法重建架构。

### 7.3 缓存机制

默认缓存目录（可被环境变量覆盖）：

- `HF_HOME`：HuggingFace 总缓存目录；
- `HF_HUB_CACHE`：模型/数据集缓存子目录；
- 默认路径：`~/.cache/huggingface/hub`。

缓存内结构：

```text
hub/
└── models--openai--clip-vit-base-patch32/
    ├── snapshots/<commit_hash>/     # 指向实体文件的快照
    └── blobs/                      # 实际存储的文件内容
```

### 7.4 离线加载

环境变量（在运行脚本前设置）：

```bash
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
```

或在代码中只读本地缓存：

```python
model = CLIPModel.from_pretrained(
    "openai/clip-vit-base-patch32",
    local_files_only=True,
)
```

前提：该模型此前已经在本机缓存过，且缓存完整。

---

## 8. 配置对象（config）与空架构实例化

加载后可直接查看配置：

```python
config = model.config
print(config.hidden_size)
print(config.num_hidden_layers)
print(config.num_attention_heads)
```

也可以先读配置、再手动创建**空架构**（参数尚未被预训练权重填充）：

```python
from transformers import CLIPConfig, CLIPModel

config = CLIPConfig.from_pretrained("openai/clip-vit-base-patch32")
model = CLIPModel(config)   # 随机初始化的空架构
# 之后再自行 load_state_dict(...) 灌入权重
```

要点：

- 修改 `config` 中的超参后再实例化，可以得到不同尺寸的架构；但新架构的参数结构必须与待加载权重匹配。
- 部分多模态模型的配置是嵌套结构，需要从子配置读取（如 `config.text_config.vocab_size`），不能直接访问顶层同名属性。

---

## 9. 架构与权重的匹配：缺失键 / 多余键

加载权重时，框架按键名把张量放入模型对应参数：

- **Missing key(s)**：权重文件里有，但当前模型没有对应参数；
- **Unexpected key(s)**：当前模型有参数，但权重文件里找不到。

常见原因：

- 用错了模型类（如图像分类模型去加载纯编码器权重）；
- 架构被自定义修改过（替换、新增、删除了层），键名与原始权重不一致；
- 配置超参与权重不对应（层数、维度被改过）。

原则（与《查看与修改模型》第 9 节一致）：**加载权重前，当前模型的参数结构必须与待加载权重的键名匹配。** 结构被改动过，就必须先重建对应的新架构，再加载权重。

---

## 10. 加载 Processor / Tokenizer

处理器（分词器/图像处理器）与模型分开加载、分开保存：

```python
from transformers import CLIPProcessor

processor = CLIPProcessor.from_pretrained("openai/clip-vit-base-patch32")

inputs = processor(
    text=["a photo of a cat", "a photo of a dog"],
    images=image_list,
    return_tensors="pt",
    padding=True,
    truncation=True,
)
```

要点：

- 预处理行为（padding、truncation、归一化方式等）记录在处理器文件里，不随模型权重走。
- 保存模型时，处理器需要单独 `save_pretrained`，否则下次加载会缺少预处理配置。

---

## 11. 设备与精度

### 11.1 选择设备

```python
import torch

device = (
    "cuda" if torch.cuda.is_available()
    else "mps" if torch.backends.mps.is_available()
    else "cpu"
)
model = model.to(device)
```

- 英伟达 GPU：`cuda`；
- Apple Silicon：`mps`；
- 其他：`cpu`。
- MPS 上部分算子可能不被支持，遇到不支持的操作时需要回退 CPU 或调整代码。

### 11.2 加载精度

```python
# 按 config/权重自带精度加载
model = AutoModel.from_pretrained("org/name", dtype="auto")

# 显式指定
model = AutoModel.from_pretrained("org/name", dtype=torch.bfloat16)
```

| 精度 | 特点 | 常见用途 |
| --- | --- | --- |
| `float32` | 默认，范围与精度均衡 | 训练、完整微调 |
| `float16` | 范围小，可能数值溢出 | 推理、现代 GPU |
| `bfloat16` | 范围大、精度低 | 现代 GPU 训练/推理 |

注意：

- 半精度加载只改变权重存储；正式训练通常仍以 fp32 权重配合混合精度（autocast）进行。
- 模型加载后再 `.to(device)` 与在加载时指定设备/`device_map`，两种方式都可以，但要避免同一模型跨设备混用张量。

---

## 12. 保存与重新加载的闭环

```python
# 保存：模型权重 + 配置
model.save_pretrained("./my_model")

# 保存：处理器/分词器（单独调用）
processor.save_pretrained("./my_model")

# 重新加载
model = CLIPModel.from_pretrained("./my_model")
processor = CLIPProcessor.from_pretrained("./my_model")
```

`save_pretrained` 写入的内容：

- `config.json`：架构配置；
- 权重文件（默认 safetensors，分片大模型带索引文件）；
- 处理器文件（若对处理器调用 `save_pretrained`）。

**注意**：不能只保存权重而删除 `config.json`。没有配置文件，`from_pretrained` 无法重建架构，加载必然失败。

---

## 13. 常见报错与排查

| 现象 / 报错 | 可能原因 | 处理 |
| --- | --- | --- |
| 404 / 仓库不存在 | 仓库 ID 拼写错误；私有仓库未授权；离线环境 | 核对 ID；私有仓库传 `token=`；确认网络或缓存 |
| `Missing key(s) in state_dict` / `Unexpected key(s)` | 架构与权重不匹配；模型类用错；结构被改过 | 核对模型类、配置与模块名；先重建对应架构再加载 |
| 权重文件缺失或加载不完整 | 下载中断；缓存损坏；磁盘空间不足 | 清理对应缓存目录后重新下载；检查磁盘 |
| 设备/张量不一致报错 | 模型与输入张量在不同设备 | 统一 `model.to(device)`，输入也移到同一设备 |
| 精度相关报错/数值异常 | 权重与激活精度不匹配 | 核对 `dtype`；半精度场景检查算子支持 |
| 提示需要 `trust_remote_code` | 仓库使用自定义建模代码 | 确认来源可信后开启；不可信则不要开启 |
| 分词器/处理器加载失败 | 只下载了模型权重，缺处理器文件 | 单独调用 `Processor/Tokenizer.from_pretrained` |
| 版本不兼容警告/报错 | `transformers` 版本过旧或过新 | 升级到兼容版本，或用 `revision` 固定配套版本 |
| 缓存持续堆积占满磁盘 | 多模型/多版本缓存未清理 | 自定义 `cache_dir`，定期清理 hub 缓存 |
| `torch_dtype` 弃用警告 | 旧参数名 | v5 改用 `dtype=` |

---

## 14. 自检清单

读完应能回答：

1. 架构、配置、权重三者分别决定什么？
2. `from_pretrained` 内部大致做了哪几步？
3. 为什么保存目录里不能删掉 `config.json`？
4. 模型权重和处理器文件为什么要分开加载？
5. 离线环境下如何加载一个之前缓存过的模型？
6. 出现 Missing / Unexpected keys，通常说明什么问题？
7. `dtype="auto"` 和显式指定 `torch.bfloat16` 有什么区别？

---

## 15. 最小可运行示例

> 以下示例需要联网下载模型；离线环境请先在有网机器上缓存，或使用本地已保存的目录。

```python
import torch
from transformers import AutoModel, AutoProcessor

# 1. 加载配置对应的模型与处理器
model_name = "openai/clip-vit-base-patch32"
model = AutoModel.from_pretrained(model_name, dtype="auto")
processor = AutoProcessor.from_pretrained(model_name)

# 2. 查看配置与结构
print(model.config.model_type)
print(model)

# 3. 选择设备并移动
device = (
    "cuda" if torch.cuda.is_available()
    else "mps" if torch.backends.mps.is_available()
    else "cpu"
)
model = model.to(device)

# 4. 参数量统计
total = sum(p.numel() for p in model.parameters())
print(f"总参数: {total:,}")

# 5. 保存到本地，再从本地闭环加载
model.save_pretrained("./my_model")
processor.save_pretrained("./my_model")

reloaded = AutoModel.from_pretrained("./my_model")
reloaded_processor = AutoProcessor.from_pretrained("./my_model")
print("闭环加载完成:", type(reloaded).__name__)
```
