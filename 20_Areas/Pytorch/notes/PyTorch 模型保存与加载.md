
## 一、前置核心概念

### 1. state_dict：模型状态字典

`state_dict` 是 PyTorch 模型/优化器自带的方法，返回一个Python字典，以`键-值`形式存储模型内部的全部状态张量。

- 只有被注册为 `nn.Parameter` 或 `buffer` 的张量才会进入 `state_dict`
- 模型的网络结构、前向计算逻辑**不包含**在 `state_dict` 中，只存在于你的代码定义里

### 2. Parameter vs Buffer：为什么 state_dict 不止“权重”

不要误以为 `state_dict` 只存权重，实际上它包含两类完全不同的张量：

|类型|本质|更新方式|典型例子|是否进`model.parameters()`|
|---|---|---|---|---|
|**Parameter（参数/权重）**|模型可学习的系数|通过反向传播求梯度，由优化器更新|线性层的`weight`、`bias`，BN层的`weight`、`bias`|是|
|**Buffer（缓冲区）**|模型的统计量/常量|按自定义规则直接赋值更新，不走梯度|BN层的`running_mean`、`running_var`，手动注册的常量张量|否|

> 核心结论：`model.state_dict()` 保存的是**模型完整状态**，包含可学习参数 + 注册缓冲区，不只是权重。Buffer 是推理时必需的状态，因此必须随模型一起保存。

#### 补充：BN 层的 buffer 更新逻辑

BatchNorm（批量归一化）的 `running_mean` / `running_var` 是最典型的 buffer：

- 训练模式（`model.train()`）下，**每个 batch 都会通过滑动平均公式更新**，贯穿所有 epoch
    
    ```
    running_mean = momentum * running_mean + (1 - momentum) * 当前batch均值
    ```
    
- 推理模式（`model.eval()`）下，停止更新，直接使用累计好的统计值
- 第一个 epoch 结束并不会得到“整个数据集的精确均值方差”，只是根据动量滑动平均的近似值；且模型权重在持续更新，中间结果数据分布会变化，因此后续 epoch 仍需继续更新

### 3. train() 与 eval() 模式

- `model.train()`：启用 Dropout、BatchNorm 统计更新，用于训练阶段
- `model.eval()`：关闭 Dropout、固定 BN 统计量，用于推理/验证阶段
- 注意：`train/eval` 是一个布尔标志，**不会被保存进 state_dict**，加载后需要手动切换
- `torch.no_grad()` 和 `torch.inference_mode()` 控制的**不是模型本身的工作模式**，而是 **PyTorch 自动求导（autograd）引擎的运行上下文**，两者目的相同，后者是优化版更强。不影响推理结果，只影响推理速度。

### 4. epoch 与 batch / step

- **epoch（轮）**：完整遍历一遍整个训练数据集，称为 1 个 epoch
- **batch / step（步）**：一次前向传播+反向更新所用的一小批数据，1 个 epoch 包含多个 step
- 模型通常按 epoch 保存，也可以按 step 保存

### 5. 优化器的 state_dict

优化器不是模型的一部分，有自己独立的 `state_dict()`，存储的是优化器自身的状态，不是模型权重：

- **无动量 SGD**：基本只存学习率、权重衰减等超参数，状态信息很少
- **带动量 SGD / Adam**：为每个参数维护动量/一阶二阶动量缓存，是断点续训的关键
- 只保存模型 `state_dict` 不保存优化器状态：恢复训练时优化器缓存清空，训练轨迹会改变，无法完全“接着上次跑”，如果需要断点续训，则需要保存优化器状态并且在续训时加载。

## 二、三种基础保存方式

### 1. 只保存 state_dict（官方推荐）

只保存模型的参数与 buffer，体积小、跨版本兼容性好，是最常用的方式。

```
# 保存
torch.save(model.state_dict(), "model_weights.pth")

# 加载：必须先实例化相同结构的模型
model = MyModel()
model.load_state_dict(torch.load("model_weights.pth"))
model.eval()  # 切换到推理模式
```

- 优点：文件轻量，兼容性强，不依赖代码环境
- 缺点：加载前必须手动定义好完全一致的模型结构
- 适用场景：推理部署、模型迁移、最终成品保存

### 2. 保存完整模型对象（不推荐长期使用）

直接序列化整个模型对象，包含结构+参数+buffer。

```
# 保存
torch.save(model, "whole_model.pth")

# 加载：无需手动定义模型类
model = torch.load("whole_model.pth")
model.eval()
```

- 优点：加载简单，不需要模型代码
- 缺点：严重依赖代码环境、PyTorch版本，文件体积大，跨项目移植容易报错
- 适用场景：临时快速保存、同环境下短时间使用

### 3. Checkpoint：训练断点存档

将训练过程中所有需要恢复的信息打包保存，用于训练中断后继续训练。

## 三、Checkpoint 详解

### 1. 标准 Checkpoint 包含内容

Checkpoint 本质就是一个自定义 Python 字典，用 `torch.save` 序列化，通常包含：

```
checkpoint = {
    "epoch": epoch,                  # 当前训练到第几个epoch
    "model_state_dict": model.state_dict(),    # 模型状态
    "optimizer_state_dict": optimizer.state_dict(),  # 优化器状态
    "scheduler_state_dict": scheduler.state_dict(),  # 学习率调度器状态（推荐）
    "loss": current_loss,            # 当前损失
    "best_acc": best_accuracy        # 历史最优指标
}
```

### 2. 保存与加载代码示例

#### 保存 Checkpoint

```
# 一般放在 epoch 结束处
checkpoint = {
    "epoch": epoch,
    "model_state_dict": model.state_dict(),
    "optimizer_state_dict": optimizer.state_dict(),
    "scheduler_state_dict": scheduler.state_dict(),
    "best_acc": best_acc
}
torch.save(checkpoint, f"checkpoint_epoch_{epoch}.pth")
```

#### 加载恢复训练

```
# 1. 先实例化模型、优化器、调度器（结构必须与保存时一致）
model = MyModel()
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
scheduler = torch.optim.lr_scheduler.StepLR(optimizer, step_size=10)

# 2. 加载 checkpoint 文件
ckpt = torch.load("checkpoint_epoch_10.pth", map_location="cuda:0")

# 3. 逐个恢复状态
model.load_state_dict(ckpt["model_state_dict"])
optimizer.load_state_dict(ckpt["optimizer_state_dict"])
scheduler.load_state_dict(ckpt["scheduler_state_dict"])
start_epoch = ckpt["epoch"] + 1  # 从下一个epoch继续
best_acc = ckpt["best_acc"]

# 4. 切换回训练模式
model.train()
```

### 3. 两种常用保存策略

1. **定期保存最近 checkpoint**
    - 每 N 个 epoch 保存一份，可只保留最新的 1~3 份，避免占用磁盘
    - 作用：训练意外中断后可以就近恢复，减少损失
2. **保存最优 checkpoint**
    - 验证集指标（准确率、损失等）刷新历史最优时才保存
    - 作用：最终用于推理的是效果最好的权重，而非最后一轮的权重

### 4. 按 epoch 存还是按 step 存

- **按 epoch 保存（最常用）**：epoch 结束时顺便跑验证集、算指标，逻辑清晰，恢复简单
- **按 step 保存**：每训练几千个 batch 保存一次
    - 适用场景：数据集极大、单个 epoch 耗时数小时，或任务容易崩溃
    - 缺点：恢复时需要记录当前 epoch 内的 batch 位置，代码更复杂

> 实践建议：中小数据集用 epoch 保存即可；超大规模训练可以“step 兜底 + epoch 存最优”结合使用。

## 四、推理部署专用导出格式（面向部署）

Checkpoint 和 `state_dict` 都是训练态格式，面向线上推理部署建议导出为标准化格式：

### 1. TorchScript

脱离 Python 环境，可在 C++ 端直接加载推理。

```
# 方式1：trace（追踪）
traced_model = torch.jit.trace(model, sample_input)
traced_model.save("model.pt")

# 加载
model = torch.jit.load("model.pt")
```

### 2. ONNX

跨框架通用格式，可对接 TensorRT、ONNX Runtime、OpenVINO 等推理引擎。

```
torch.onnx.export(
    model,
    sample_input,
    "model.onnx",
    opset_version=17,
    input_names=["input"],
    output_names=["output"]
)
```

## 五、常见坑与最佳实践



### 3. 模型结构不匹配

如果模型有增删层、改了维度，直接加载会报错，可以用 `strict=False` 跳过不匹配的键：

```
model.load_state_dict(torch.load("model.pth"), strict=False)
```

> 注意：仅用于微调、部分加载等场景，需自行确认风险。


### 6. 文件后缀说明

- `.pth` / `.pt` 只是约定俗成的后缀，本质都是 pickle 序列化文件，没有格式区别
- Checkpoint 也常用 `.ckpt` 后缀，仅为语义区分，底层逻辑完全一样





**序列化（Serialization）：** 将内存中的 Python 对象转换为可存储的字节数据。

**反序列化（Deserialization）：** 将文件中的字节数据重新转换为内存中的 Python 对象。




