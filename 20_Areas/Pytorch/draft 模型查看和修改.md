
# 查看模型与修改模型（PyTorch 通用参考）

> **适用范围**
>
> ：任何基于 
>
> `nn.Module`
>
>  的 PyTorch 模型（包括 HuggingFace 模型、自定义模型）。
>  本文只讲 " 如何查看模型结构、如何在不重写 
>
> `forward`
>
>  的前提下运行时替换 / 冻结 / 新增模块 "，不涉及任何具体微调方法（LoRA、Prompt Tuning 等）。
> **前置要求**
>
> ：会安装并导入 PyTorch，理解张量（tensor）、参数（parameter）、梯度（gradient）的基本概念。
> **引用方式**
>
> ：其他笔记中遇到 "怎么找到某一层"" 能不能不改代码换掉某一层 ""哪些参数在训练" 等问题时，直接引用本文对应小节。



***

## 目录



1. 模型的本质：一棵嵌套的 `nn.Module` 树

2. 查看模型：API 对照表

3. 定位目标层（按类型、按名称、按正则）

4. 查看参数：形状、梯度、设备、精度、可训练状态

5. 修改模型：运行时替换子模块

6. 注册规则：什么才会被 `state_dict` 收录

7. 冻结与解冻参数

8. 批量递归替换

9. 结构变化对保存 / 加载的影响

10. 常见坑与报错排查

11. 自检清单

12. 最小可运行示例



***

## 1. 模型的本质：一棵嵌套的 `nn.Module` 树

一个 `nn.Module` 内部可以包含多个子模块（子层），子模块又可以继续包含子模块，整体形成一棵树。例如：



```
TinyMLP
├── fc1: Linear(8, 16)
├── act: ReLU
└── fc2: Linear(16, 3)
```

模型的属性按三类分别注册：

| 注册类别 | 存放位置          | 内容                                       | 是否参与梯度更新 |
| ---- | ------------- | ---------------------------------------- | -------- |
| 子模块  | `_modules`    | 嵌套的 `nn.Module`                          | 视其内部参数而定 |
| 参数   | `_parameters` | `nn.Parameter`（权重、偏置）                    | 默认是，可冻结  |
| 缓冲区  | `_buffers`    | 不训练的状态张量（如 `BatchNorm` 的 `running_mean`） | 否        |
| 普通属性 | Python 对象属性   | 数字、字符串、普通列表等                             | —        |

**关键结论**：`forward()` 里写的 `self.fc1(x)`，在每次调用时才通过属性查找找到当前挂在 `fc1` 上的模块。这正是 " 替换层不用改 `forward`" 的基础（见第 5 节）。



***

## 2. 查看模型：API 对照表

### 2.1 结构遍历 API



| 方法                                    | 返回内容                   | 遍历层级  | 带名称                               |
| ------------------------------------- | ---------------------- | ----- | --------------------------------- |
| `model.children()`                    | 直接子模块对象                | 只看一层  | 否                                 |
| `model.named_children()`              | `(name, module)` 元组    | 只看一层  | 是                                 |
| `model.modules()`                     | 所有模块对象（含模型自身）          | 递归整棵树 | 否                                 |
| `model.named_modules()`               | `(name, module)` 元组    | 递归整棵树 | 是                                 |
| `model.parameters()`                  | 所有 `Parameter`         | 递归    | 否                                 |
| `model.named_parameters()`            | `(name, param)` 元组     | 递归    | 是                                 |
| `model.buffers()` / `named_buffers()` | 缓冲区张量                  | 递归    | 可选名称                              |
| `model.state_dict()`                  | `OrderedDict: 名称 → 张量` | 递归    | 是（含 buffer，不含 `requires_grad` 信息） |

补充说明：



* `named_modules()` 第一个返回的是模型自身，名称为空字符串 `''`。

* `named_parameters()` 默认 `remove_duplicate=True`，共享权重不会重复列出。

* `parameters()` 不包含 buffer；`state_dict()` 同时包含参数和持久化 buffer。

* 按名字直接取对象（PyTorch ≥ 1.9）：



```
model.get_submodule("fc2")   # 按点分路径取子模块
model.get_parameter("fc2.weight")
model.get_buffer("..." )
```

### 2.2 打印整体结构



```
print(model)                       # 树形结构：层类型、输入输出维度
type(model)                        # 模型类，如 TinyMLP / CLIPModel
isinstance(model, nn.Module)       # True
```

HuggingFace 模型还可以看配置对象：

```
model.config                       # 架构超参（层数、隐藏维度等），详见《HF 模型加载》
```

### 2.3 统计参数量



```
total = sum(p.numel() for p in model.parameters())
trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)

print(f"总参数: {total:,}")
print(f"可训练参数: {trainable:,}")
print(f"可训练比例: {100 * trainable / total:.4f}%")
```



* `numel()` 返回张量元素个数。

* 只统计 `parameters()`，buffer 不计入参数量。



***

## 3. 定位目标层（按类型、按名称、按正则）

### 3.1 按类型查找



```
from torch import nn

for name, module in model.named_modules():
    if isinstance(module, nn.Linear):
        print(name, module)
```

### 3.2 按名称查找

模块名称是点分路径，对应属性的嵌套层级：



```
vision_model.encoder.layers.0.self_attn.q_proj
└── 顶层模块  └── 逐层属性 ────────────────┘
```



```
for name, module in model.named_modules():
    if "q_proj" in name:
        print(name, type(module).__name__)
```

### 3.3 按正则匹配（可批量选中一类层）



```
import re

pat = re.compile(r"self_attn\.(q|v)_proj$")
for name, module in model.named_modules():
    if pat.search(name) and isinstance(module, nn.Linear):
        print(name, module)
```




***

## 4. 查看参数：形状、梯度、设备、精度、可训练状态



```
for name, param in model.named_parameters():
    print(
        name,
        tuple(param.shape),      # 形状，如 (768, 768)
        param.dtype,             # 精度，如 torch.float32
        param.device,             # 所在设备，cpu / cuda / mps
        param.requires_grad,     # 是否参与训练
        param.grad is not None,  # 本次反向后是否已有梯度
    )
```

要点：



* `nn.Linear(in, out)` 的 `weight` 形状是 `(out, in)`，前向计算为 `y = xWᵀ + b`。

* 冻结后的参数 `.grad` 通常为 `None`，但这不代表梯度没有流经它（见 7.3）。

* 一个模型里所有参数应当处于同一设备、同一精度；跨设备 / 精度运算会直接报错。



***

## 5. 修改模型：运行时替换子模块

### 5.1 直接赋值替换



```
# 假设原模型里有一层：attention.q_proj: Linear(768, 768)
new_layer = MyNewLayer(...)
attention.q_proj = new_layer
# 等价写法：
setattr(attention, "q_proj", new_layer)
```

也可以用显式注册方法：



```
attention.add_module("q_proj", new_layer)
```

### 5.2 为什么不需要修改原模型的 `forward`

原 `forward` 中的调用形式不变：



```
def forward(self, x):
    Q = self.q_proj(x)   # 运行时查找当前挂在 q_proj 上的模块
    ...
```



* 替换前：`self.q_proj` 是 `nn.Linear`，调用它的 `forward`。

* 替换后：`self.q_proj` 是新模块，自动调用新模块的 `forward`。

**前提是接口契约一致**（见 5.4）。

### 5.3 Python 对象引用



```
self.original_layer = original_layer
assert self.original_layer is original_layer   # True：保留的是同一对象
```

把已有层对象赋给新模块的属性，不会复制权重；新模块持有的就是原对象。反过来，**对模型对象内部子模块的赋值是原地修改**：调用某个 "改造模型" 的函数后，传入的原变量就已经是改造后的模型，它并不是一份未改动的备份。

### 5.4 替换前必须核对的接口契约



| 契约项         | 说明                                    |
| ----------- | ------------------------------------- |
| 输入维度        | 新层接收的特征维度要与上游输出一致                     |
| 输出维度        | 新层输出维度要与下游期望一致                        |
| 精度 `dtype`  | 与原层 / 上游张量一致，必要时在构造时指定                |
| 设备 `device` | 与原层在同一设备；跨设备运算会报错                     |
| 调用签名        | `forward(x)` 接收几个参数、是否需要关键字参数         |
| 返回类型        | 返回张量还是 `(张量, ...)` 元组 / 字典，要与下游解析方式一致 |

### 5.5 新增一个子模块

在自定义模型的 `__init__` 中直接赋值即可自动注册：



```
class MyModel(nn.Module):
    def __init__(self, in_dim, num_classes):
        super().__init__()
        self.fc1 = nn.Linear(in_dim, 128)
        self.head = nn.Linear(128, num_classes)   # 新模块，自动注册

    def forward(self, x):
        return self.head(self.fc1(x))
```



***

## 6. 注册规则：什么才会被 `state_dict` 收录

`nn.Module.__setattr__` 在赋值时判断值的类型：



| 赋的值                     | 注册到           | 会出现在 `parameters()` / `state_dict()` 中吗 |
| ----------------------- | ------------- | --------------------------------------- |
| `nn.Parameter`          | `_parameters` | 是                                       |
| `nn.Module`             | `_modules`    | 是（递归收录其参数）                              |
| 普通数字、字符串、对象             | 普通属性          | **否**                                   |
| 普通 `list` / `dict` 装着模块 | 普通属性          | **否**                                   |

**坑**：把多个模块塞进普通列表或字典，它们不会被自动注册，遍历和保存时都找不到。需要用容器模块：



```
self.layers = nn.ModuleList([nn.Linear(8, 16), nn.Linear(16, 3)])
self.heads  = nn.ModuleDict({"a": nn.Linear(16, 2), "b": nn.Linear(16, 4)})
self.seq    = nn.Sequential(nn.Linear(8, 16), nn.ReLU(), nn.Linear(16, 3))
```



***

## 7. 冻结与解冻参数

### 7.1 冻结



```
# 递归冻结整个模型（原地修改）
model.requires_grad_(False)

# 等价的逐参数写法
for p in model.parameters():
    p.requires_grad = False
```

### 7.2 解冻



```
model.requires_grad_(True)

# 只解冻某一部分
for name, p in model.named_parameters():
    if "head" in name:
        p.requires_grad = True
```

### 7.3 冻结 ≠ 梯度不穿过它



* 冻结的参数不会累积 `.grad`，也不应传给优化器更新。

* 但前向计算照常经过它，梯度仍然可以穿过该层，继续向前传播到更前面的可训练参数。

* 查看可训练状态：



```
for name, p in model.named_parameters():
    print(name, p.requires_grad)
```

### 7.4 冻结顺序是一个常见坑

正确顺序：**先冻结原模型，再注入 / 创建新的可训练层**。

如果顺序反过来 —— 先注入新层，再执行 `model.requires_grad_(False)`—— 新创建的参数也会被一并冻住，导致模型无法训练。

### 7.5 优化器只接收可训练参数



```
optimizer = torch.optim.AdamW(
    [p for p in model.parameters() if p.requires_grad],
    lr=1e-4,
)
```

即使把冻结参数传进优化器，它们没有梯度也不会更新；显式过滤可以避免优化器为其分配动量等状态。



***

## 8. 批量递归替换

遍历直接子模块并递归，按谓词判断是否替换：



```
def replace_recursive(module, predicate, builder):
    """
    module:      根模块
    predicate:   接收子模块，返回 True 表示需要替换
    builder:     接收原子模块，返回新模块
    """
    for child_name, child in list(module.named_children()):
        if predicate(child):
            setattr(module, child_name, builder(child))
        else:
            replace_recursive(child, predicate, builder)
```

使用示例（把所有 `nn.Linear` 换成自定义层）：



```
replace_recursive(
    model,
    predicate=lambda m: isinstance(m, nn.Linear),
    builder=lambda old: MyWrapper(old, r=8, alpha=16),
)
```

要点：



* 用 `named_children()`（一层）+ 递归，而不是 `named_modules()`（已含后代），避免重复替换。

* 遍历前 `list(...)` 快照，避免遍历过程中修改字典导致迭代异常。



***

## 9. 结构变化对保存 / 加载的影响

替换模块会改变模型内部结构，进而改变 `state_dict()` 的键名。例如：



| 替换前键名           | 替换后键名                          |
| --------------- | ------------------------------ |
| `q_proj.weight` | `q_proj.original_layer.weight` |
| `q_proj.bias`   | `q_proj.original_layer.bias`   |
| 无               | `q_proj.lora_A.weight`         |
| 无               | `q_proj.lora_B.weight`         |

基本原则：**加载权重时，当前模型的参数结构必须与待加载权重的键名匹配。** 结构变了，就必须先重建对应的新架构再加载权重；详见《HF 模型加载》与后续 "保存与加载" 文档。



***

## 10. 常见坑与报错排查



| 现象 / 报错                                         | 原因                    | 处理                                               |
| ----------------------------------------------- | --------------------- | ------------------------------------------------ |
| 新层出现在 `parameters()` / `state_dict()` 里找不到      | 用普通 list/dict 装模块，未注册 | 改用 `nn.ModuleList` / `ModuleDict` / `Sequential` |
| 替换后维度不匹配报错                                      | 新旧层输入 / 输出维度不一致       | 核对 `in_features` / `out_features`                |
| `Expected all tensors to be on the same device` | 新旧层或上下游张量在不同设备        | 统一 `.to(device)`，构造新层时对齐原层设备                     |
| `Expected ... dtype` 类报错                        | 精度不一致                 | 构造新层时对齐原层 `dtype`                                |
| 新层返回元组 / 字典，下游解包失败                              | 返回类型与下游解析不一致          | 保持返回张量，或同步修改下游调用                                 |
| 注入新层后模型完全不更新                                    | 注入后又执行了全局冻结           | 调整顺序：先冻结原模型，再注入新层                                |
| 替换后旧层仍被其他引用持有                                   | 存在别名引用                | 检查是否有第二处属性指向旧层                                   |
| `named_modules()` 中同一模块出现多次                     | 模块被多处共享（共享权重）         | 属正常现象；`named_parameters` 默认去重                    |
| 统计参数时漏算了某些张量                                    | 把 buffer 当成参数         | 区分 `parameters()` 与 `buffers()`                  |
| 推理结果异常                                          | 忘记切换 `eval()`         | 推理前 `model.eval()`，训练前 `model.train()`           |



***

## 11. 自检清单

读完应能回答：



1. `children()` 与 `named_modules()` 的区别是什么？

2. 为什么替换子模块后，原 `forward` 不需要改动？

3. 把一个普通 Python 列表赋给模型属性，里面的层会被 `state_dict()` 收录吗？

4. 冻结一个权重后，梯度还能不能穿过它流向前序可训练层？

5. 为什么 "先注入新层、再全局冻结" 是错误顺序？

6. 替换模块后，`state_dict()` 的键名一定会变吗？



***

## 12. 最小可运行示例



```
import torch
from torch import nn


class TinyMLP(nn.Module):
    def __init__(self, in_dim=8, hidden=16, out_dim=3):
        super().__init__()
        self.fc1 = nn.Linear(in_dim, hidden)
        self.act = nn.ReLU()
        self.fc2 = nn.Linear(hidden, out_dim)

    def forward(self, x):
        return self.fc2(self.act(self.fc1(x)))


model = TinyMLP()
x = torch.randn(4, 8)

# 1. 查看结构
print(model)
# TinyMLP(
#   (fc1): Linear(in_features=8, out_features=16, bias=True)
#   (act): ReLU()
#   (fc2): Linear(in_features=16, out_features=3, bias=True)
# )

# 2. 遍历模块与参数
for name, module in model.named_modules():
    print(name, type(module).__name__)

for name, param in model.named_parameters():
    print(name, tuple(param.shape), param.requires_grad)

# 3. 按类型查找
for name, module in model.named_modules():
    if isinstance(module, nn.Linear):
        print("Linear:", name, module)

# 4. 替换 fc2：输出类别数改为 5
old_fc2 = model.fc2
model.fc2 = nn.Linear(16, 5)
print(model.fc2 is not old_fc2)   # True
print(model.fc2.in_features, model.fc2.out_features)  # 16 5

# 5. 冻结整个模型
model.requires_grad_(False)
print(next(model.parameters()).requires_grad)          # False

# 6. 参数量统计
total = sum(p.numel() for p in model.parameters())
trainable = sum(p.numel() for p in model.parameters() if p.requires_grad)
print(f"总参数 {total:,}，可训练 {trainable:,}")
```