
你看到的这行代码：

```
X_train, y_train = X[:train_split], y[:train_split]
```

使用的是 Python 的**多重赋值（Multiple Assignment）**，也称为解包赋值（Unpacking Assignment）。它并不是 PyTorch 特有的语法。

## **1. 多重赋值的基本语法**

最简单的例子：

```
a, b = 10, 20
```

等价于：

```
a = 10b = 20
```

赋值运算符左右两侧的位置一一对应。

也可以同时给多个变量赋值：

```
a, b, c = 10, 20, 30name, age = "Tom", 25x, y = torch.tensor([1, 2]), torch.tensor([3, 4])
```

左右两侧的数量通常必须一致，否则会报错。


## **5. 多重赋值还有哪些用途？**

### **用途一：交换两个变量**

传统写法：

```
a = 10b = 20temp = aa = bb = temp
```

Python 写法：

```
a = 10b = 20a, b = b, a
```

结果：

```
a  # 20b  # 10
```

由于 Python 会先计算右侧，所以不会出现原有数值被提前覆盖的问题。

### **用途二：接收函数的多个返回值**

```
def calculate(a, b):    return a + b, a * bs, p = calculate(3, 4)print(s)  # 7print(p)  # 12
```

### **用途三：获取张量各个维度的大小**

这种写法在深度学习源码中非常常见。

```
x = torch.randn(32, 128, 768)batch_size, seq_len, hidden_size = x.shape
```

等价于：

```
batch_size = x.shape[0]seq_len = x.shape[1]hidden_size = x.shape[2]
```

### **用途四：遍历批量训练数据**

以后学习 PyTorch 的 `DataLoader` 时，你会经常见到：

```
for X_batch, y_batch in train_dataloader:    y_pred = model(X_batch)    loss = loss_fn(y_pred, y_batch)
```

这里的 `X_batch, y_batch` 同样使用了解包赋值。

## **6. 与其他赋值方式的区别**

|赋值方式|示例|结果|
|---|---|---|
|普通赋值|`a = 10`|a 为 10|
|多重赋值|`a, b = 10, 20`|a 为 10，b 为 20|
|链式赋值|`a = b = 10`|a、b 均为 10|
|解包赋值|`a, b = [10, 20]`|a 为 10，b 为 20|
|扩展解包|`a, *b = [1, 2, 3]`|a 为 1，b 为 [2, 3]|
|交换赋值|`a, b = b, a`|交换两个变量的值|

**原教程采用这种写法，仅仅是为了让代码更加简洁，并突出输入数据和标签数据同步划分的关系。**

可迭代对象