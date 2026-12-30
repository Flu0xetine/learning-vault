装饰器主要面向这样一种需求：

**希望在不修改原函数内部代码、不改变原函数调用方式的情况下，为函数增加额外的功能，并且这些功能可以被多个函数复用。**

## 1. 为什么需要装饰器？

假设我们正在编写一个深度学习项目，有三个函数。

```
def train():
    print("训练模型")


def evaluate():
    print("评估模型")


def predict():
    print("模型预测")
```

现在有一个新需求，需要统计每个函数的运行时间。

### 方法一：直接修改原函数

```
def train():
    start = time.time()

    print("训练模型")

    end = time.time()
    print(end - start)


def evaluate():
    start = time.time()

    print("评估模型")

    end = time.time()
    print(end - start)
```

存在几个问题：

- 大量重复代码。
- 计时逻辑与业务逻辑混在一起。
- 如果需要修改计时方式，就要修改所有函数。
- 如果原函数来自第三方库，不方便直接修改。

### 方法二：将计时逻辑封装为函数

```
def timer(func):
    start = time.time()

    func()

    end = time.time()
    print(end - start)
```

调用方式变为：

```
timer(train)
timer(evaluate)
timer(predict)
```

这样解决了代码复用的问题，但又产生了一个问题：

**原来的函数调用方式发生了变化。**

假设项目中有 100 个地方调用了 `train()`，如果都需要计时，就需要将这些地方全部修改成 `timer(train)`。

### 方法三：使用装饰器

```
def timer(func):

    def wrapper(*args, **kwargs):
        start = time.time()

        result = func(*args, **kwargs)

        end = time.time()
        print(end - start)

        return result

    return wrapper
```

只需要在函数定义处添加装饰器。

```
@timer
def train():
    print("训练模型")


@timer
def evaluate():
    print("评估模型")


@timer
def predict():
    print("模型预测")
```

原来的调用代码完全不需要修改。

```
train()
evaluate()
predict()
```

以后如果不需要计时了，删除 `@timer` 即可。


## 3. 哪些需求适合使用装饰器？

当多个函数具有不同的核心功能，却需要某些相同的附加功能时，就可以考虑使用装饰器。

|应用场景|附加功能|
|---|---|
|运行计时|统计函数执行时间|
|日志记录|自动记录函数的调用信息|
|权限验证|执行函数前检查用户权限|
|异常重试|函数执行失败后自动重试|
|缓存|相同参数直接返回之前的计算结果|
|参数校验|执行函数前检查参数是否合法|
|PyTorch 推理|自动关闭梯度记录|



**普通函数封装解决的是代码复用问题，装饰器在此基础上进一步解决了如何在保持原有调用方式的同时，灵活地为函数扩展功能的问题。**

# Python 装饰器（Decorator）

装饰器是 Python 中一种非常实用的语法，在 PyTorch 中也经常出现，例如：

```
@torch.no_grad()
def predict(model, x):
    return model(x)
```

要真正理解装饰器，需要先理解 Python 中函数的几个特点。


1. 函数也是对象 函数可以作为参数传递 函数可以作为返回值
2. 装饰器的实现原理
3. `@` 语法糖
4. 通用装饰器
5. 带参数的装饰器
6. PyTorch 中的装饰器

## 1. 函数也是对象

[[可调用对象Callable]]

## 4. 装饰器的实现原理

现在，将前面三个知识点结合起来。

假设我们有一个函数。

```
def hello():
    print("Hello World")
```

希望每次执行这个函数时，都能自动打印开始和结束信息，同时保持原函数的代码不变。

可以这样实现：

```
def decorator(func):

    def wrapper():
        print("函数开始执行")
        func()
        print("函数执行结束")

    return wrapper
```

使用它：

```
def hello():
    print("Hello World")


hello = decorator(hello)

hello()
```

输出：

```
函数开始执行
Hello World
函数执行结束
```

这就是一个完整的装饰器。

其中最关键的是这一行：

```
hello = decorator(hello)
```

我们将它拆开理解。

### 第一步：将原函数传入装饰器

```
decorator(hello)
```

此时装饰器中的 `func` 指向原来的 `hello` 函数。

### 第二步：定义新的函数

```
def wrapper():
    print("函数开始执行")
    func()
    print("函数执行结束")
```

这个新函数包含了原函数的调用以及额外增加的功能。

由于闭包机制，它能够保留对原函数的引用。

### 第三步：返回新的函数

```
return wrapper
```

注意，此时还没有执行 `wrapper()`。

### 第四步：重新赋值

```
hello = decorator(hello)
```

相当于将返回的 `wrapper` 函数赋值给变量 `hello`。

此时各个变量的指向发生了变化。

|变量|装饰前|装饰后|
|---|---|---|
|`hello`|原始函数|wrapper 函数|
|`func`（闭包中）|—|原始函数|

因此，之后每次执行：

```
hello()
```

实际上调用的都是 `wrapper()`，而 `wrapper()` 内部又调用了原始函数。

**装饰器的本质就是接收一个函数，返回一个增强后的函数。** 这是最常见的函数装饰器实现方式。

## 5. `@` 语法糖

Python 提供了更加简洁的装饰器写法。

```
def decorator(func):

    def wrapper():
        print("函数开始执行")
        func()
        print("函数执行结束")

    return wrapper


@decorator
def hello():
    print("Hello World")


hello()
```

其中：

```
@decorator
def hello():
    print("Hello World")
```

完全等价于：

```
def hello():
    print("Hello World")

hello = decorator(hello)
```

`@` 只是 Python 提供的语法糖，帮助我们自动完成函数的包装和重新赋值。

### 装饰器什么时候执行？

这里非常容易混淆。

```
def decorator(func):
    print("执行装饰器")

    def wrapper():
        print("执行包装函数")
        func()

    return wrapper


@decorator
def hello():
    print("执行原始函数")


print("开始调用")

hello()
hello()
```

输出：

```
执行装饰器
开始调用
执行包装函数
执行原始函数
执行包装函数
执行原始函数
```

可以发现：

- `decorator` 在执行到函数定义时就会执行。
- `wrapper` 在每次调用被装饰的函数时执行。
- 原始函数在 `wrapper` 内部被调用。

这两个执行阶段一定要区分清楚。

## 6. 通用装饰器

前面的装饰器存在两个问题。

- 原函数如果需要传入参数怎么办？
- 原函数如果存在返回值怎么办？

例如：

```
def add(a, b):
    return a + b
```

需要将装饰器修改为：

```
def decorator(func):

    def wrapper(*args, **kwargs):
        print("函数开始执行")

        result = func(*args, **kwargs)

        print("函数执行结束")

        return result

    return wrapper
```

使用：

```
@decorator
def add(a, b):
    return a + b


result = add(1, 2)

print(result)
```

输出：

```
函数开始执行
函数执行结束
3
```

其中：

|代码|作用|
|---|---|
|`*args`|接收任意数量的位置参数|
|`**kwargs`|接收任意数量的关键字参数|
|`func(*args, **kwargs)`|将参数解包并传递给原函数|
|`return result`|将原函数的返回值返回给调用者|

### 保留原函数信息

装饰后还会出现一个问题。

```
print(add.__name__)
```

输出：

```
wrapper
```

因为此时 `add` 指向的是 `wrapper` 函数。

可以使用 Python 内置标准库中的 `functools.wraps` 保留原函数的名称、文档字符串等信息。

```
from functools import wraps


def decorator(func):

    @wraps(func)
    def wrapper(*args, **kwargs):
        print("函数开始执行")

        result = func(*args, **kwargs)

        print("函数执行结束")

        return result

    return wrapper
```

此时：

```
@decorator
def add(a, b):
    """计算两个数之和"""
    return a + b


print(add.__name__)  # add
print(add.__doc__)   # 计算两个数之和
```

`@wraps(func)` 本身也是一个装饰器。

### 实际应用：统计函数运行时间

```
import time
from functools import wraps


def timer(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        start = time.perf_counter()

        result = func(*args, **kwargs)

        end = time.perf_counter()

        print(f"{func.__name__} 耗时 {end - start:.4f} 秒")

        return result

    return wrapper
```

之后可以直接用于不同的函数。

```
@timer
def train():
    time.sleep(2)


@timer
def predict():
    time.sleep(1)


train()
predict()
```

示例输出：

```
train 耗时 2.0021 秒
predict 耗时 1.0012 秒
```

我们只需要实现一次计时逻辑，就可以复用到多个函数上。

## 7. 带参数的装饰器

前面的装饰器使用方式是：

```
@decorator
```

但有时候我们希望给装饰器本身传递参数，例如让某个函数重复执行三次。

```
@repeat(3)
def hello():
    print("Hello World")
```

这就需要在原来的装饰器外面再增加一层函数。

```
from functools import wraps


def repeat(n):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            for _ in range(n):
                func(*args, **kwargs)

        return wrapper

    return decorator
```

使用：

```
@repeat(3)
def hello():
    print("Hello World")


hello()
```

输出：

```
Hello World
Hello World
Hello World
```

这里的三层函数各自负责不同的事情。

|函数|接收的参数|作用|
|---|---|---|
|`repeat`|装饰器参数 `n`|创建装饰器|
|`decorator`|原始函数 `func`|创建包装函数|
|`wrapper`|原始函数的调用参数|执行增强后的逻辑|

理解带参数装饰器的关键，依然是将 `@` 展开。

```
@repeat(3)
def hello():
    print("Hello World")
```

等价于：

```
def hello():
    print("Hello World")


hello = repeat(3)(hello)
```

进一步拆分：

```
# 第一步：生成装饰器
decorator = repeat(3)

# 第二步：使用装饰器包装原函数
hello = decorator(hello)

# 第三步：调用包装后的函数
hello()
```

因此，普通装饰器和带参数装饰器的区别可以总结为：

```
@decorator
# 等价于
func = decorator(func)
```

```
@decorator(x)
# 等价于
func = decorator(x)(func)
```

## 8. PyTorch 中的装饰器

结合你之前学习的上下文管理器，来看一个非常典型的例子。

### 使用上下文管理器

```
def predict(model, x):
    with torch.no_grad():
        return model(x)
```

### 使用装饰器

```
@torch.no_grad()
def predict(model, x):
    return model(x)
```

对于这个普通预测函数，两者效果相同，都会在执行模型预测时关闭梯度记录，并在退出时恢复之前的梯度模式。

根据刚才学到的知识，第二种写法可以展开为：

```
def predict(model, x):
    return model(x)


predict = torch.no_grad()(predict)
```

我们甚至可以利用上下文管理器，自己实现一个具有类似功能的装饰器。

```
import torch
from functools import wraps


def my_no_grad(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        with torch.no_grad():
            return func(*args, **kwargs)

    return wrapper
```

使用：

```
@my_no_grad
def predict(model, x):
    return model(x)
```

这样就将上下文管理器和装饰器联系起来了。

|对比项|上下文管理器|装饰器|
|---|---|---|
|语法|`with`|`@`|
|作用范围|指定代码块|通常是整个函数|
|核心作用|管理进入和退出时的操作|包装函数，增加或改变行为|
|PyTorch 示例|`with torch.no_grad():`|`@torch.no_grad()`|

## 9. 总结

学习装饰器，最重要的是理解下面这个通用模板。

```
from functools import wraps


def decorator(func):

    @wraps(func)
    def wrapper(*args, **kwargs):

        # 执行原函数之前的操作

        result = func(*args, **kwargs)

        # 执行原函数之后的操作

        return result

    return wrapper
```

以及这一条等价关系：

```
@decorator
def func():
    pass
```

等价于：

```
def func():
    pass

func = decorator(func)
```

**只要理解了函数可以作为参数传入、作为返回值返回，以及闭包可以保留对原函数的引用，装饰器就没有什么神秘的地方了。**