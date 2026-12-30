
### **4.6.2 通过代码理解参数注册**

```
class Example(nn.Module):    def __init__(self):        super().__init__()        self.a = torch.randn(            3, requires_grad=True        )        self.b = nn.Parameter(            torch.randn(3)        )model = Example()for name, param in model.named_parameters():    print(name, param)
```

输出只会包含：

```
b Parameter containing:
tensor([...], requires_grad=True)
```

尽管 `a` 也能够参与自动求导，但是：

```
optimizer = torch.optim.Adam(    model.parameters(),    lr=0.001)
```

优化器只能通过 `model.parameters()` 获取到 `b`，而不会获取到 `a`。

除非另外显式地将 `a` 交给优化器。

因此，Class Token 必须注册为模型参数，才能按照常规模型训练流程自动更新。
