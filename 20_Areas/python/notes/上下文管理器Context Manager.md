## 1. 为什么需要上下文管理器？
假设我们需要读取一个文件，通常需要三个步骤：
```python
# 1. 打开文件
f = open("data.txt", "r")

# 2. 使用文件
data = f.read()

# 3. 关闭文件
f.close()
```
但如果第二步出现异常呢？
```python
f = open("data.txt", "r")

data = f.read()
result = 1 / 0  # 发生异常

f.close()       # 无法执行
```
为了保证文件能够正常关闭，我们可以使用 `try...finally`。
```python
f = open("data.txt", "r")

try:
    data = f.read()
    result = 1 / 0
finally:
    f.close()
```
这样即使发生异常，`finally` 中的代码也会执行。
但每次都需要这样写，显然比较麻烦，于是 Python 提供了上下文管理器。最大的好处是**将重复的准备工作和清理工作封装起来，实现代码复用**。
```python
with open("data.txt", "r") as f:
    data = f.read()
    result = 1 / 0
```
无论是否发生异常，退出 `with` 代码块时，文件都会自动关闭。

## 2. 上下文管理器的工作原理
一个对象只要实现了以下两个特殊方法，就可以作为同步上下文管理器使用。

|方法|执行时机|作用|
|---|---|---|
|`__enter__()`|进入 `with` 代码块时|执行准备工作|
|`__exit__()`|离开 `with` 代码块时|执行清理或状态恢复工作|

我们可以自己实现一个最简单的上下文管理器。
```python
class MyContext:
    def __enter__(self):
        print("进入上下文")

    def __exit__(self, exc_type, exc_value, traceback):
        print("退出上下文")
```
使用它：
```python
print("开始")

with MyContext():
    print("执行代码")

print("结束")
```
输出：
```text
开始
进入上下文
执行代码
退出上下文
结束
```
整个执行过程如下。
```mermaid
flowchart TD
    A["创建 MyContext 对象"] --> B["调用 __enter__()"]
    B --> C["执行 with 内部代码"]
    C --> D{"是否发生异常？"}
    D -->|否| E["调用 __exit__(None, None, None)"]
    D -->|是| F["调用 __exit__ 并传入异常信息"]
    E --> G["继续执行后续代码"]
    F --> H{"是否抑制异常？"}
    H -->|是| G
    H -->|否| I["继续向外抛出异常"]
```
注意，只有 `__enter__()` 成功执行后，Python 才会保证调用对应的 `__exit__()`。

## 3. `as` 的作用是什么？
我们经常看到这样的写法：
```python
with open("data.txt", "r") as f:
    data = f.read()
```
那么 `f` 到底是什么？

**`as` 后面的变量接收的是 `__enter__()` 方法的返回值。**
例如：
```python
class MyContext:
    def __enter__(self):
        print("进入上下文")
        return 100

    def __exit__(self, exc_type, exc_value, traceback):
        print("退出上下文")
```
```python
with MyContext() as x:
    print(x)
```
输出：
```text
进入上下文
100
退出上下文
```
当然，也可以返回对象本身。
```python
class MyContext:
    def __enter__(self):
        return self

    def hello(self):
        print("Hello")

    def __exit__(self, exc_type, exc_value, traceback):
        print("退出上下文")
```
```python
with MyContext() as obj:
    obj.hello()
```
输出：
```text
Hello
退出上下文
```
因此，下面两种写法均合法。
```python
with MyContext():
    pass
```
```python
with MyContext() as obj:
    pass
```
区别在于是否需要使用 `__enter__()` 的返回值。

## 4. `__exit__()` 为什么有这么多参数？
```python
def __exit__(self, exc_type, exc_value, traceback):
    ...
```
除了 `self`，另外三个参数都与异常处理有关。

|参数|含义|正常执行时|
|---|---|---|
|`exc_type`|异常类型|`None`|
|`exc_value`|异常实例|`None`|
|`traceback`|异常的调用栈信息|`None`|

例如：
```python
class MyContext:
    def __enter__(self):
        print("进入上下文")

    def __exit__(self, exc_type, exc_value, traceback):
        print("异常类型：", exc_type)
        print("异常内容：", exc_value)
        print("退出上下文")
```
```python
with MyContext():
    result = 1 / 0
```
输出包含：
```text
进入上下文
异常类型： <class 'ZeroDivisionError'>
异常内容： division by zero
退出上下文
```
随后 Python 仍然会向外抛出 `ZeroDivisionError`。

### `__exit__()` 的返回值
`__exit__()` 的返回值可以控制是否继续向外抛出异常。

|返回值|作用|
|---|---|
|`True`|抑制异常，继续执行后续代码|
|`False`|继续向外抛出异常|
|`None`|继续向外抛出异常，默认情况|

例如：
```python
def __exit__(self, exc_type, exc_value, traceback):
    print("退出上下文")
    return True
```
此时：
```python
with MyContext():
    result = 1 / 0

print("继续执行")
```
即使发生异常，也能够执行最后的 `print()`。

实际开发中，一般不建议随意抑制所有异常。

## 5. 示例

### 5.1 PyTorch 中的上下文管理器
#### 5.1.1 使用 `torch.no_grad()` 暂停梯度记录
我们知道，PyTorch 默认会在满足条件时记录计算图，以便后续进行反向传播。
```python
import torch

x = torch.tensor(2.0, requires_grad=True)
y = x ** 2
print(y.requires_grad)  # True
```
但在模型预测时，通常不需要计算梯度。
```python
with torch.no_grad():
    y = x ** 2
    print(y.requires_grad)  # False

z = x ** 2
print(z.requires_grad)      # True
```
为什么退出 `with` 后又可以记录梯度了？

因为 `torch.no_grad()` 是一个上下文管理器。

我们可以通过以下代码观察梯度模式的变化。
```python
print(torch.is_grad_enabled())      # True

with torch.no_grad():
    print(torch.is_grad_enabled())  # False

print(torch.is_grad_enabled())      # True
```

#### 5.1.2 手动实现一个简化版 `torch.no_grad()`
结合刚才学习的知识，我们完全可以自己实现它的核心逻辑。
```python
class MyNoGrad:
    def __enter__(self):
        # 保存原来的梯度模式
        self.prev = torch.is_grad_enabled()

        # 关闭梯度记录
        torch.set_grad_enabled(False)

    def __exit__(self, exc_type, exc_value, traceback):
        # 恢复原来的梯度模式
        torch.set_grad_enabled(self.prev)
```
使用：
```python
x = torch.tensor(2.0, requires_grad=True)

with MyNoGrad():
    y = x ** 2
    print(y.requires_grad)  # False

z = x ** 2
print(z.requires_grad)      # True
```
这就是 `torch.no_grad()` 的核心工作原理。

#### 5.1.3 为什么要保存原来的状态？
你可能会想，直接这样写不就行了吗？
```python
def __enter__(self):
    torch.set_grad_enabled(False)

def __exit__(self, exc_type, exc_value, traceback):
    torch.set_grad_enabled(True)
```
问题在于上下文管理器可以嵌套使用。
```python
with torch.no_grad():
    print(torch.is_grad_enabled())      # False

    with torch.no_grad():
        print(torch.is_grad_enabled())  # False

    print(torch.is_grad_enabled())      # False

print(torch.is_grad_enabled())          # True
```
如果内层退出时直接设置为 `True`，就会破坏外层的梯度模式。

因此，正确的逻辑是**进入时保存原状态，退出时恢复原状态**。

#### 5.1.4 PyTorch 中其他常见的上下文管理器
|上下文管理器|作用|
|---|---|
|`torch.no_grad()`|暂时关闭梯度记录|
|`torch.enable_grad()`|暂时开启梯度记录|
|`torch.set_grad_enabled(mode)`|根据参数控制梯度模式|
|`torch.inference_mode()`|关闭梯度记录，并进一步减少推理开销|
|`torch.autocast()`|自动混合精度计算|

这里还需要注意 `model.eval()` 和 `torch.no_grad()` 的区别。
```python
model.eval()

with torch.no_grad():
    y_pred = model(X_test)
```
- `model.eval()` 改变模型的训练状态，影响 Dropout、BatchNorm 等模块，需要调用 `model.train()` 切换回训练模式。
- `torch.no_grad()` 改变当前线程的梯度模式，退出上下文后自动恢复。
两者相互独立。

## 6. 使用装饰器实现上下文管理器
除了定义类，Python 还提供了一种更简洁的实现方式，即使用 `contextlib.contextmanager`。
```python
from contextlib import contextmanager

@contextmanager
def my_context():
    print("进入上下文")

    try:
        yield 100
    finally:
        print("退出上下文")
```
使用：
```python
with my_context() as x:
    print(x)
```
输出：
```text
进入上下文
100
退出上下文
```
两种实现方式的对应关系如下。

|类实现|`@contextmanager` 实现|
|---|---|
|`__enter__()`|`yield` 之前的代码|
|`__enter__()` 的返回值|`yield` 传出的值|
|`with` 内部代码执行|生成器暂停期间|
|`__exit__()` 中的清理工作|`finally` 中的代码|

同样可以用这种方式实现简化版 `torch.no_grad()`。
```python
from contextlib import contextmanager

@contextmanager
def my_no_grad():
    prev = torch.is_grad_enabled()
    torch.set_grad_enabled(False)

    try:
        yield
    finally:
        torch.set_grad_enabled(prev)
```
```python
with my_no_grad():
    y = x ** 2
```

## 7. 总结
上下文管理器是一种用于管理资源和临时状态的机制。
```text
with 上下文管理器 as 变量:
    执行代码
```
可以将其简单理解为：
```text
执行准备工作

try:
    执行代码
finally:
    执行清理工作
```
这是简化理解，完整的上下文管理器还支持异常处理和异常抑制。
