
## 1. LoRA 解决什么问题

全参数微调需要更新模型里的所有权重；LoRA 的思路是：**冻结原始权重，在旁边加一条可训练的低秩旁路**，用少量参数拟合权重的增量。

- 原始权重不更新，省掉大部分梯度和优化器状态；
- 旁路参数可训练，允许模型内部表示随任务调整；
- 训练完成后，旁路增量可以并入原始权重，推理时不留额外分支。


## 2. 低秩增量与初始化

### 2.1 两个小矩阵怎样改变一个线性层

把单个输入写成列向量 $x$，原线性层的输出为 $y_0=Wx+b$。为了让输出适应新任务，可以给权重加一个增量 $\Delta W$。标准 LoRA 用两个矩阵的乘积和一个缩放系数表示这个增量。

$$
s=\frac{\alpha}{r},\qquad \Delta W=sBA,\qquad W'=W+\Delta W
$$

代入线性层，得到训练时实际计算的两条分支。

$$
y=\underbrace{Wx+b}_{\text{base}}+\underbrace{sB(Ax)}_{\text{LoRA}}
$$

对照第 3.1 节的 `forward()`，`self.base(x)` 保留原输出，`self.A(x)` 先降维，`self.B(...)` 再把维度恢复到与原输出相同。两层之间没有激活函数，所以可以用矩阵乘积 $BA$ 表示它们的联合作用。推理时也可以预先算出 $W'$，把两条分支合并成一个线性层。

### 2.2 为什么叫低秩，能少训练多少参数

以 `nn.Linear(768, 768)` 和 $r=8$ 为例。PyTorch 把线性层的权重按“输出维度 × 输入维度”排列。

| 权重 | 形状 | 参数量 | 作用 |
| --- | --- | ---: | --- |
| $W$ | 768 × 768 | 589,824 | 冻结，保留原投影 |
| $A$ | 8 × 768 | 6,144 | 训练，将 768 维压到 8 维 |
| $B$ | 768 × 8 | 6,144 | 训练，将 8 维还原为 768 维 |

虽然 $BA$ 的形状和 $W$ 一样，但增量必须经过 8 维的中间表示，所以 $\operatorname{rank}(\Delta W)\leq 8$。**受限的是增量的秩，原权重和合并后的权重都可以有更高的秩。**

忽略偏置，单个投影只训练 $8(768+768)=12{,}288$ 个参数，比直接训练 $W$ 少约 97.92%。整个 CLIP 的统计口径见第 3.2 节。

### 2.3 既然最终只乘一个数，为什么要写成 α/r

固定 $r$ 时，可以直接指定缩放系数。比如 $r=8$、$\alpha=16$ 时，前向计算就是原输出加上两倍的 LoRA 输出。

把它写成 $\alpha/r$ 是标准 LoRA 的缩放约定。$BA$ 的每个元素由 $r$ 项相加得到，改变 $r$ 会改变求和项数。除以 $r$ 再乘 $\alpha$，可以把它理解为先对这些项取平均，再调节整体大小。这个约定不保证不同秩下的更新幅度完全相同。

| $r$ | $\alpha$ | 实际系数 $s$ | 对照时改变了什么 |
| ---: | ---: | ---: | --- |
| 8 | 16 | 2 | 本例基线 |
| 16 | 16 | 1 | 秩上限提高，系数减半 |
| 16 | 32 | 2 | 秩上限提高，系数与基线相同 |

因此，比较不同 $r$ 时，若希望**显式缩放系数**保持不变，可以让 $\alpha$ 随 $r$ 同比例变化。

### 2.4 为什么 A 随机初始化，B 置零

先看输出。初始化时 $B=0$，所以 $sB(Ax)=0$。此时即便 $A$ 是随机的，模型也保留了原来的输出。

再看梯度。设上游梯度为 $g=\partial L/\partial y$，对单个样本有

$$
\frac{\partial L}{\partial B}=s\,g(Ax)^\top,\qquad
\frac{\partial L}{\partial A}=s\,B^\top g x^\top .
$$

| 初始状态 | A 的首次梯度 | B 的首次梯度 |
| --- | --- | --- |
| A 随机，B 为零 | 零 | 通常非零 |
| A 为零，B 随机 | 通常非零 | 零 |
| A、B 都为零 | 零 | 零 |

第一次反向传播时，$B$ 的梯度取决于 $Ax$，即使 $B$ 为零也可以得到非零梯度。优化器更新 $B$ 后，第二次反向传播时 $A$ 通常也能收到非零梯度。若两者都从零开始，两个梯度都会被另一个零矩阵乘掉。



## 3. 手动实现 LoRA
给 CLIP 所有 Transformer 层的 QV 添加 lora 分支。

### 3.1 定义 LoRA 线性层

```python
# nn.Linear 的 weight 形状为 [输出维度, 输入维度]，A 先降维，B 再升维。
class LoRALinear(nn.Module):
    def __init__(self, linear, r, alpha):
        super().__init__()
        self.base = linear
        self.A = nn.Linear(linear.in_features, r, bias=False)
        self.B = nn.Linear(r, linear.out_features, bias=False)
        self.scale = alpha / r
        nn.init.zeros_(self.B.weight)  # 初始增量为 0

    def forward(self, x):
        return self.base(x) + self.scale * self.B(self.A(x))
```

`self.base` 保留原线性层。A 沿用随机初始化，B 显式置零。两条分支输出形状相同，所以原模型仍然可以调用 `self.q_proj(x)`。

### 3.2 冻结原模型并替换 Q、V

```python
def inject(model, r=8, alpha=16):
    # 冻结原模型。每个新加载的模型只注入一次。
    model.requires_grad_(False)

    # 遍历图像编码器的所有 Transformer 层
    for block in model.vision_model.encoder.layers:
        attn = block.self_attn

        # 保留原来的投影层，分别给 Q 和 V 添加 LoRA 分支
        attn.q_proj = LoRALinear(attn.q_proj, r, alpha)
        attn.v_proj = LoRALinear(attn.v_proj, r, alpha)

r = 8
alpha = 16
inject(model, r, alpha)
```

> [!important] 先冻结，再注入
> `requires_grad_(False)` 冻结调用时已有的参数。随后创建的 A、B 默认可训练。若完成注入后再冻结整个模型，A、B 也会被冻结。

CLIP ViT-B/32 的图像编码器有 12 层。每层改造 Q 和 V 两个投影，共训练 $12 \times 2 \times 12{,}288=294{,}912$ 个参数，约占注入后模型总参数量的 **0.195%**。

### 3.3 训练时只需关注优化器

在注入后创建优化器，让它拿到新加入的 A、B。把下面筛选出的 `trainable_params` 传给原来的优化器即可。

```python
trainable_params = [p for p in model.parameters() if p.requires_grad]
```

清空梯度、前向传播、计算损失、反向传播和更新参数都沿用原来的训练循环。冻结层依然可以向前面的可训练层传递梯度。

### 3.4 训练后保存与恢复

本例只训练 A、B，因此按 `requires_grad` 筛选即可提取适配器。保存基础模型标识、秩和缩放参数，方便重建结构。

```python
lora_weights = {
    name: param.detach()
    for name, param in model.named_parameters()
    if param.requires_grad
}

torch.save({
    "base": BASE,
    "r": r,
    "alpha": alpha,
    "lora_weights": lora_weights
}, "clip_lora.pt")
```

加载时先恢复相同的基础权重，再调用同一个 `inject()` 创建 A、B，最后加载它们的数值。

```python
checkpoint = torch.load("clip_lora.pt", weights_only=True)
restored = CLIPModel.from_pretrained(checkpoint["base"])
inject(restored, checkpoint["r"], checkpoint["alpha"])
restored.load_state_dict(checkpoint["lora_weights"], strict=False)
```

> [!warning] `strict=False` 不会创建 LoRA 层
> 它允许适配器文件缺少已加载的基础权重，也可能让拼错的参数名被忽略。若跳过 `inject()`，即使加载没有报错，也可能没有恢复任何 LoRA 参数。

## 4. 使用 PEFT

### 4.1 自动注入

```python
from peft import LoraConfig, get_peft_model, PeftModel

base = CLIPModel.from_pretrained(BASE)
config = LoraConfig(
    r=8,
    lora_alpha=16,
    target_modules=r"vision_model\..*self_attn\.(q_proj|v_proj)"
)

# 代替手写的 LoRALinear 和 inject()
peft_model = get_peft_model(base, config)
```

`vision_model` 限定图像编码器，`(q_proj|v_proj)` 选中 Q 和 V。若仅传入 `["q_proj", "v_proj"]`，文本编码器中的同名层也会被选中。

**训练时**，把第 3.3 节的 `model.parameters()` 换成 `peft_model.parameters()`，前向传播也使用 `peft_model`。其余步骤不变。

### 4.2 训练后保存与恢复

```python
peft_model.save_pretrained("clip_peft_lora")

base = CLIPModel.from_pretrained(BASE)
loaded = PeftModel.from_pretrained(base, "clip_peft_lora")
```

`save_pretrained()` 仅保存lora适配器配置和权重。加载时，`PeftModel.from_pretrained()` 根据配置自动重建 LoRA 层并填入参数。若要继续训练适配器，在加载时传入 `is_trainable=True`。


