# 理解 PyTorch 的 `backward()`

## 张量与计算图

直接创建的输入、标签和模型参数通常是叶子张量。在默认梯度模式下，如果一个可求导操作至少有一个输入需要梯度，autograd 就会记录这次运算，计算得出来的是非叶子张量，非叶子张量的 grad 的唯一作用就是往前传，所以他不需要存下来。

除了 `device`、`dtype` 和 `shape`，`tensor` 还有三个关键属性。

| 属性 | 含义 |
| --------------- | -------------------------------------------------------------------- |
| `requires_grad` | 表示是否需要对这个张量求梯度。 |
| `grad_fn` | 指向生成该张量的运算所对应的反向节点，记录了反向传播所需的信息（计算方式和操作数等）。叶子张量的 `grad_fn` 为 `None`。 |
| `grad` | 保存累积的梯度，初始为 `None`。默认情况下，反向传播会把结果写入需要梯度的叶子张量的 `.grad`。 |

## 前向传播：建立计算图

```python
import torch

x = torch.tensor(2.0, requires_grad=True)
a = x ** 2
b = 3 * x
loss = a + b
```

前向计算逐步建立有向无环图。对反向节点调用 `name()` 可以查看其类型；查看 `next_functions` 可以知道梯度会沿哪些连接传回去。

下表的箭头表示**反向**传递方向，表中的 `acc` 代表 `a.grad_fn.next_functions[0][0]`，即两条支路共用的梯度累积节点。叶子张量的 `x.grad_fn` 为 `None`。

| 执行的语句                   | 得到的值 | 记录的求导信息                                            | 执行后已有的图                                                                   |
| ----------------------- | ---: | -------------------------------------------------- | ------------------------------------------------------------------------- |
| `x = torch.tensor(...)` |    2 | `x` 是叶子，`x.grad_fn` 为 `None`                       | 只有 `x`，还没有运算边                                                             |
| `a = x ** 2`            |    4 | `a.grad_fn` 记录信息，`a.grad_fn.next_functions` 指向下一节点 | `a.grad_fn` → `acc`                                                       |
| `b = 3 * x`             |    6 | `b.grad_fn` 记录信息，`b.grad_fn.next_functions` 指向下一节点 | `a.grad_fn` → `acc`；`b.grad_fn` → `acc`                                   |
| `loss = a + b`          |   10 | `loss.grad_fn` 同上。                                 | `loss.grad_fn` → `a.grad_fn` → `acc`；`loss.grad_fn` → `b.grad_fn` → `acc` |

记录信息：记录了运算规则以及求导所需的值，比如第 2 步记录指数和底数，第 3 步记录系数 3，第 4 步仅记录运算规则，因为求导必为 1。

此时 `loss` 已有数值和 `grad_fn`，但 `x.grad` 仍为 `None`。

```mermaid
flowchart LR
    subgraph F["前向计算图"]
        direction TB
        fx["x"] -->|"x²"| fa["a"]
        fx -->|"3x"| fb["b"]
        fa --- fj@{ shape: junction }
        fb --- fj
        fj -->|"a + b"| fl["loss"]
    end
    subgraph R["反向计算图"]
        direction TB
        rl["loss"] -->|"a + b"| rj@{ shape: junction }
        rj --> ra["a"]
        rj --> rb["b"]
        ra -->|"x²"| rx["x"]
        rb -->|"3x"| rx
    end
    F ~~~ R
    classDef junction fill:transparent,stroke:transparent,stroke-width:0px;
    class fj,rj junction;
```

## 反向传播

每个运算节点收到上游梯度，按本步的求导规则计算各输入的梯度贡献，再沿图传回去。

1. 调用 `loss.backward()`。`loss` 对自身的导数为 1，因此 `loss.grad_fn` 收到起始梯度 1。
2. `loss = a + b` 对 `a`、`b` 的局部导数都是 1，所以 `a` 和 `b` 各收到 `1 × 1 = 1`。
3. `a` 收到 1，对 `x` 的局部导数是 `2x = 4`，向 `x` 传回 `1 × 4 = 4`。`b` 收到 1，对 `x` 的局部导数是 3，向 `x` 传回 `1 × 3 = 3`。
4. `x` 收到来自 `a` 的 4 和来自 `b` 的 3，累积得到 `x.grad = 7`。此时 `x` 的值仍为 2。

a,b,loss都是非叶子张量，收到的 grad 也不需要保存下来，唯一的作用就是往前传。
最后的 `x` 之所以对两条路传的梯度求和，不是因为 `loss = a + b` 做的是加法，是因为多元复合函数求导的链式法则：

若 $L=f(u_1(x),\ldots,u_k(x))$，则

$$
\frac{dL}{dx}
=\sum_{i=1}^{k}\frac{\partial f}{\partial u_i}\frac{du_i}{dx}.
$$

**若 `loss` 改为 `loss = a * b` 时**，重新运行前向计算，仍取 `x = 2`，从空的 `x.grad` 开始。

1. 前向得到 `loss = 4 × 6 = 24`。调用 `loss.backward()`，`loss.grad_fn` 收到起始梯度 1。
2. `loss = a * b` 对 `a` 的局部导数是 `b = 6`，对 `b` 的局部导数是 `a = 4`。因此 `a` 收到 `1 × 6 = 6`，`b` 收到 `1 × 4 = 4`。
3. `a` 收到 6，对 `x` 的局部导数是 `2x = 4`，向 `x` 传回 `6 × 4 = 24`。`b` 收到 4，对 `x` 的局部导数是 3，向 `x` 传回 `4 × 3 = 12`。
4. `x` 收到来自 `a` 的 24 和来自 `b` 的 12，最后依然是累积，得到 `x.grad = 36`。

## 对应到一次模型训练

把上例中要调整的参数改名为 `w`，把系数 3 作为输入 `x` 传给模型。模型内没有变量接住 `a * b`，损失函数也被挪到了模型外。

```python
import torch
from torch import nn

class Model(nn.Module):
    def __init__(self):
        super().__init__()
        self.w = nn.Parameter(torch.tensor(2.0))

    def forward(self, x):
        a = self.w ** 2
        b = x * self.w
        return a * b

model = Model()
loss_fn = nn.MSELoss()
optimizer = torch.optim.SGD(model.parameters(), lr=0.001)

x = torch.tensor(3.0)        # 输入数据
target = torch.tensor(20.0)  # 这个输入对应的目标值

# 对一个样本做一次训练更新
optimizer.zero_grad(set_to_none=True)
pred = model(x)
loss = loss_fn(pred, target)
loss.backward()
optimizer.step()
```

`a * b`没有在模型内用变量暂存但是也建立了一个乘法节点，`pred = model(x)`不建立节点，在执行 `loss = loss_fn(pred, target)` 时先后建立了减法和平方节点，计算图才最终完整。

`loss.backward()` 执行后，反向传播的任务大功告成。

最后，`optimizer.step()` 会遍历这个优化器创建时传入的参数，只对 `.grad` 不是 `None` 的参数执行更新规则。

**待理解：** `a` 对 `x` 的导数其实在前向传播过程中就已经可以算出来并暂存了，但是 pytorch 默认的反向模式没有这么做，而是在反向传播时才计算，为什么？什么是前向模式自动微分？
