
张量区分叶子和非叶子张量：输入、标签值和权重参数通常是叶子节点，其他由 autograd 记录的运算
产生的结果是非叶子（至少要有一个输入张量需要梯度，`x.requires_grad=True`）。
反而言之，只有非叶子张量需要记录导数

tensor 除了device,dtype,shape还有
|   |   |
|---|---|
|`w.requires_grad`|`True`，表示在正常的梯度模式下，要追踪涉及 `w` 的可求导运算|
|`w.grad_fn`|一个节点，记录了求导所需的信息（计算方式和操作数），叶子张量的是 none
|`w.grad`|该参数累积的梯度|

前向计算时，会自动构建一个有向无环的计算图，a.grad_fn是其中一个节点，a.grad_fn.next_functions指向下一节点，name记录节点类型，说明是什么计算，此外还记录了各个操作数的值。

```
x = torch.tensor(2.0, requires_grad=True)
a = x ** 2
b = 3 * x
loss = a + b
```

| 执行到哪一行                    | 这一行新建的 Tensor  | 这一行建立的求导信息                                                                           |
| ------------------------- | -------------- | ------------------------------------------------------------------------------------ |
| ① `x = torch.tensor(...)` | `x`，值为 `2`     | `x.requires_grad=True`。`x` 是直接创建的叶子张量，`x.grad_fn=None`。                              |
| ② `a = x ** 2`            | `a`，值为 `4`     | `a.grad_fn` 指向平方节点。节点保留求导需要的底数 `x` 和指数 `2`，并将该点的下一节点指向`x` 的累积节点。                     |
| ③ `b = 3 * x`             | `b`，值为 `6`     | `b.grad_fn` 指向另一个乘法节点。对 `x` 求导要用系数 `3`。并将该点的下一节点指向`x` 的累积节点。                         |
| ④ `loss = a + b`          | `loss`，值为 `10` | `loss.grad_fn` 指向这次 `a + b` 的加法节点。它保留操作数 `a` 和 `b`，并分别连接到 `a.grad_fn` 和 `b.grad_fn`。 |
（表格中补上每一行结束后图的状态）


反向传播 每个节点做三件事 收到梯度，根据自己的求导规则计算，沿 next_function传下去

1.从 `loss` 开始，起始梯度是 `1`，1 被交给loss.grad_fn

2.loss 收到 1，对 a,b分别求导得 1，1。传出1 \* 1 和 1 \* 1
3.a收到 1，对 x 求导得4 传出1 \* 4 ,b收到 1，传出 3
4.x 收到4 和 3 累积得 7

最后的 x 之所以对两条路传的梯度求和不是因为loss = a + b 做的是加法，是因为多元复合函数求导的链式法则：设 \(u_1(x),\ldots,u_k(x)\) 都依赖于 \(x\)，而 \(L=f(u_1(x),\ldots,u_k(x))\)。
公式就是\[ \boxed{\frac{dL}{dx} =\sum_{i=1}^{k} \frac{\partial f}{\partial u_i}\,\frac{du_i}{dx}} \]

就算 loss = a\*b 也是累积:
(照上面的格式补个例子)


把上面的 x 想象成要调整的参数，常数想象成模型的输入，再把损失的计算从模型中拿出来，就变成了常见的样子（假设只有一个输入）

```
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

这里模型中没有用一个变量暂存a\*b，loss 也在模型定义的外边，计算图在执行`pred = model(x)`后接长了一步，在执行`loss = loss_fn(pred, target)`后才最终完整
`loss.backward()`执行后，反向传播的任务大功告成。




### 1. 前向传播只算预测值


**前向模式自动微分**？
