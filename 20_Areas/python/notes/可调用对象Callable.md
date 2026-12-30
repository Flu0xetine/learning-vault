## 1. 为什么需要可调用对象？
### 1.1 PyTorch 中的线性层
在 PyTorch 中，我们经常看到两次看起来很像的调用。
```python
import torch

linear = torch.nn.Linear(in_features=2, out_features=6)
x = torch.ones(1, 2)
output = linear(x)
```
`Linear(...)` 创建了一个线性层实例。既然 `linear` 已经是一个对象了，为什么还能像函数一样写成 `linear(x)`？这样写有什么好处？

假设用一个普通函数完成线性变换，每次调用时都可以显式传入输入、权重和偏置。
```python
import torch.nn.functional as F

x2 = torch.zeros(1, 2)
y1 = F.linear(x, linear.weight, linear.bias)
y2 = F.linear(x2, linear.weight, linear.bias)
```
如果权重和偏置由线性层自己保存，调用时就只需要传入新的输入。
```python
y1 = linear(x)
y2 = linear(x2)
```
**同一个线性层可以反复使用自己的权重和偏置处理不同的输入。** 调用 `linear(x)` 时，PyTorch 通过从 `nn.Module` 继承的 `__call__` 机制执行前向计算。训练时，优化器可以更新这些参数。
```python
linear.weight        # 权重参数
linear.bias          # 偏置参数
linear.parameters()  # 获取模型参数
linear.state_dict()  # 获取模型状态
```

### 1.2 给 `sorted()` 传入自定义排序规则
假设我们想把一组数按它们与 10 的距离从近到远排列。`sorted()` 会把每个数单独传给 `key`，那么目标值 10 放在哪里？

可以让一个对象记住目标值，每次调用时只传入待比较的数。
```python
class DistanceTo:
    def __init__(self, target):
        self.target = target

    def __call__(self, number):
        return abs(number - self.target)

distance = DistanceTo(10)
print(distance(7))                          # 3
print(sorted([7, 15, 9], key=distance))     # [9, 7, 15]
```
这里传给 `key` 的是 `distance` 本身。`sorted()` 依次调用 `distance(7)`、`distance(15)` 和 `distance(9)`，得到距离 3、5、1，再按距离排列原来的数。

这两个例子有一个共同点。**对象可以保存参数或配置，同时像函数一样接收输入、返回结果。** 只要支持约定的调用方式，这样的对象也可以传给 `sorted()` 等需要调用它的函数。

## 2. 函数对象与可调用对象
**函数对象是可调用对象。** 在 Python 中，支持用 `obj(...)` 这种语法调用的对象称为可调用对象（callable）。函数、类和某些实例都可以被调用。

Python 执行 `def` 语句时会创建函数对象。首次导入普通的 `.py` 模块时，Python 会执行模块的顶层代码，包括其中的函数定义。首次导入常规包时，也会执行包的 `__init__.py` 文件。
```text
Object（对象）
├── Callable Object（可调用对象）
│   ├── Function（函数）
│   ├── Method（方法）
│   ├── Class（类）
│   └── 实现了 __call__ 的类实例
└── Non-callable Object（不可调用对象）
    ├── 整数实例
    ├── 字符串实例
    └── 列表实例
```
> 这张图按对象是否可调用进行分类，图中的层级不表示类的继承关系。

### 2.1 函数是一等对象（First-class Object）

在 Python 中，函数和整数、字符串一样，可以赋值给变量、存入容器、作为参数传递，也可以作为返回值。

```python
def hello():
    print("Hello World")

a = hello
assert a is hello
a()  # 打印 Hello World
```

`a = hello` 让两个名字指向同一个函数对象。加上括号，含义就变了。

| 写法 | 含义 |
|---|---|
| `hello` | 获取函数对象 |
| `hello()` | 调用函数并得到返回值 |
| `a = hello` | 将名字 a 绑定到函数对象 |
| `a = hello()` | 先打印 Hello World，再将返回值 None 赋给 a |

还可以把函数存入字典，根据需要选择要调用的函数。

```python
operations = {"absolute": abs, "maximum": max, "minimum": min}
assert operations["absolute"](-5) == 5
```

### 2.2 高阶函数（Higher-order Function）

接收函数作为参数，或者返回函数的函数，称为高阶函数。

**函数作为参数**

```python
def execute(func):
    func()

execute(hello)  # 打印 Hello World
```

传入 `hello` 时，形参 `func` 指向原函数。执行到 `func()` 时才会调用它。第 1.2 节中的 `sorted()` 也是高阶函数，它通过 `key` 接收一个可调用对象。

**函数作为返回值**

```python
def outer():
    def inner():
        print("Hello World")

    return inner

a = outer()  # 创建并返回 inner 函数，此时没有打印
a()          # 调用 inner，打印 Hello World
```

如果把 `return inner` 改成 `return inner()`，执行 `outer()` 时就会打印 Hello World，随后返回 None。此时再执行 `a()` 就会报错，因为 None 不可调用。

### 2.3 闭包（Closure）

回到第 1.2 节的排序问题。每次调用排序规则时只传入一个数，如何让函数记住目标值？

```python
def distance_to(target):
    def distance(number):
        return abs(number - target)

    return distance

distance_10 = distance_to(10)
distance_20 = distance_to(20)

assert distance_10(7) == 3
assert distance_20(7) == 13
assert sorted([7, 15, 9], key=distance_10) == [9, 7, 15]
```

两次调用 `distance_to()` 都已经结束，为什么两个函数还能分别使用 10 和 20？

每次调用 `distance_to()` 都会创建一个新的 `distance` 函数。它保留了对这次调用中外层变量 `target` 的引用，因此之后仍能访问这个变量。这样的函数及其捕获的外层变量构成了**闭包**。

与第 1.2 节的 `DistanceTo` 对照，两种写法都能把配置和调用时的输入分开。

| 对比项 | 闭包 | 可调用实例 |
|---|---|---|
| 创建 | `distance = distance_to(10)` | `distance = DistanceTo(10)` |
| 保存目标值 | 外层变量 `target` | 实例属性 `self.target` |
| 执行逻辑 | 内部函数 `distance` | 方法 `__call__` |
| 使用 | `distance(7)` | `distance(7)` |

只需要记住少量配置时，闭包很简洁。如果还需要提供多个方法来查看、修改或保存状态，类通常更方便，例如第 1.1 节的 PyTorch 线性层。

### 2.4 函数名称的重新绑定

函数名也可以重新绑定到其他对象。观察下面两次调用分别执行了哪个函数。

```python
def hello():
    print("原始函数")

original = hello

def hello():
    print("新的函数")

hello()     # 打印 新的函数
original()  # 打印 原始函数
```

第二次执行 `def hello` 时，Python 创建了新的函数对象，并将名字 `hello` 绑定到它。此前保存的 `original` 仍然指向原来的函数。

理解了重新绑定，就可以读懂 [[draft 装饰器Decorator|装饰器]] 中常见的这行代码。

```python
hello = decorator(hello)
```

Python 先计算右侧，把当前的 `hello` 传给装饰器，再将左侧的名字 `hello` 绑定到装饰器的返回值。如果返回的是包装函数，它就可以通过闭包保留对原函数的引用。之后调用 `hello()` 时，包装函数仍然能调用原函数。

## 3. 用 `callable()` 判断对象是否可调用
```python
callable(len)         # True
callable(len("abc"))  # False
```
第一行检查函数 `len` 本身。第二行先调用 `len("abc")`，再检查返回的整数 `3`。

- `True` 表示对象看起来可以调用，但调用仍可能失败。例如，`len()` 缺少必需的参数，会抛出 `TypeError`。
- `False` 表示调用该对象一定会失败。

📖 [Python 内置函数 — callable()](https://docs.python.org/zh-cn/3/library/functions.html#callable)

## 4. 用 `__call__` 让实例可以调用
在类中定义 `__call__` 方法，就可以像调用函数一样调用这个类的实例。
```python
class Counter:
    def __init__(self):
        self.value = 0

    def __call__(self):
        self.value += 1
        return self.value

counter = Counter()
other = Counter()

assert counter() == 1
assert counter() == 2
assert other() == 1
```
`Counter()` 调用类，创建计数器。`counter()` 调用已有的实例，每次都把它的 `value` 加 1。`other` 有自己的计数，所以第一次调用 `other()` 得到 1。

## 5. 在类型注解中用 `Callable` 描述调用方式
```python
from collections.abc import Callable

def measure(text: str, key: Callable[[str], int]) -> int:
    return key(text)

assert measure("pear", len) == 4
```
这里传给 `measure` 的是函数 `len` 本身。执行 `key(text)` 时，实际调用的是 `len("pear")`。

`Callable[[str], int]` 表示调用方会传入一个字符串，并期望得到一个整数。类型注解供读者和类型检查工具使用，Python 默认不会在运行时强制检查它。

