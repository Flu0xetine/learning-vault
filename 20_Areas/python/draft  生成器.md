# Python 生成器（Generator）

## 1. 生成器面向什么需求？

假设我们需要生成 100 万个数字的平方，并逐个使用。

按照普通函数的写法：

```
def get_squares(n):
    result = []

    for i in range(n):
        result.append(i ** 2)

    return result
```

调用：

```
squares = get_squares(1000000)

for num in squares:
    print(num)
```

这种方式存在两个问题。

- **内存开销大**。需要将 100 万个计算结果全部存储在内存中。
- **等待时间长**。必须等所有数字计算完成，才能拿到第一个结果。

但实际上，我们每次只需要使用一个数字。

有没有办法**需要一个就计算一个，用完之后再计算下一个**？

这就是生成器所解决的问题。

```
def get_squares(n):
    for i in range(n):
        yield i ** 2
```

调用方式基本不变：

```
squares = get_squares(1000000)

for num in squares:
    print(num)
```

整个过程中，生成器无须提前计算并保存全部结果。

这种机制称为**惰性求值（Lazy Evaluation）**。

---

## 2. 什么是生成器？

生成器是一种特殊的迭代器，能够在执行过程中暂停，并在下一次调用时从暂停的位置继续执行。

Python 提供了两种创建生成器的方式。

- 生成器函数（Generator Function）
- 生成器表达式（Generator Expression）

先来看生成器函数。

### 2.1 普通函数

```
def func():
    print("开始执行")
    return 1
    print("继续执行")
    return 2
```

调用：

```
x = func()
print(x)
```

输出：

```
开始执行
1
```

一旦执行到 `return`，本次函数调用就结束了，后面的代码不会执行。

### 2.2 生成器函数

将 `return` 替换成 `yield`。

```
def func():
    print("开始执行")
    yield 1

    print("继续执行")
    yield 2

    print("再次执行")
    yield 3
```

调用：

```
g = func()
print(g)
```

输出类似：

```
<generator object func at 0x...>
```

注意，这里甚至没有打印 `"开始执行"`。

**调用生成器函数时，Python 会创建一个生成器对象，函数体中的代码暂时不会执行。**

那么，什么时候才会执行呢？

---

## 3. `yield` 和 `next()` 的工作原理

### 第一次调用

```
print(next(g))
```

输出：

```
开始执行
1
```

执行过程：

```
def func():
    print("开始执行")
    yield 1             # 暂停在这里，返回 1

    print("继续执行")
    yield 2

    print("再次执行")
    yield 3
```

执行到 `yield 1` 时，生成器会：

1. 将 `1` 交给调用者。
2. 暂停函数的执行。
3. 保留当前执行状态，包括局部变量和执行位置。

### 第二次调用

```
print(next(g))
```

输出：

```
继续执行
2
```

执行过程：

```
def func():
    print("开始执行")
    yield 1

    print("继续执行")    # 从上一次暂停的位置恢复
    yield 2             # 再次暂停

    print("再次执行")
    yield 3
```

### 第三次调用

```
print(next(g))
```

输出：

```
再次执行
3
```

### 第四次调用

```
print(next(g))
```

抛出异常：

```
StopIteration
```

因为函数已经执行完毕，没有更多数据可以提供。

### 整体执行流程

生成器调用者生成器调用者#chatgpt-mermaid-_r_aiv_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(26, 28, 31);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_aiv_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_aiv_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_aiv_ .error-icon{fill:rgba(255, 255, 255, 0.9607843137254902);}#chatgpt-mermaid-_r_aiv_ .error-text{fill:rgb(26, 28, 31);stroke:rgb(26, 28, 31);}#chatgpt-mermaid-_r_aiv_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_aiv_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_aiv_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_aiv_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_aiv_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_aiv_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_aiv_ .marker{fill:rgba(26, 28, 30, 0.49411764705882355);stroke:rgba(26, 28, 30, 0.49411764705882355);}#chatgpt-mermaid-_r_aiv_ .marker.cross{stroke:rgba(26, 28, 30, 0.49411764705882355);}#chatgpt-mermaid-_r_aiv_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-_r_aiv_ p{margin:0;}#chatgpt-mermaid-_r_aiv_ .actor{stroke:rgb(83, 154, 248);fill:rgb(224, 237, 254);stroke-width:1;}#chatgpt-mermaid-_r_aiv_ rect.actor.outer-path[data-look="neo"]{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aiv_ rect.note[data-look="neo"]{stroke:rgb(107, 198, 127);fill:rgba(255, 255, 255, 0.9607843137254902);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aiv_ text.actor>tspan{fill:rgb(26, 28, 31);stroke:none;}#chatgpt-mermaid-_r_aiv_ .actor-line{stroke:rgba(26, 28, 30, 0.49411764705882355);}#chatgpt-mermaid-_r_aiv_ .innerArc{stroke-width:1.5;stroke-dasharray:none;}#chatgpt-mermaid-_r_aiv_ .messageLine0{stroke-width:1.5;stroke-dasharray:none;stroke:rgb(106, 107, 109);}#chatgpt-mermaid-_r_aiv_ .messageLine1{stroke-width:1.5;stroke-dasharray:2,2;stroke:rgb(106, 107, 109);}#chatgpt-mermaid-_r_aiv_ [id$="-arrowhead"] path{fill:rgb(106, 107, 109);stroke:rgb(106, 107, 109);}#chatgpt-mermaid-_r_aiv_ .sequenceNumber{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_aiv_ [id$="-sequencenumber"]{fill:rgb(106, 107, 109);}#chatgpt-mermaid-_r_aiv_ [id$="-crosshead"] path{fill:rgb(106, 107, 109);stroke:rgb(106, 107, 109);}#chatgpt-mermaid-_r_aiv_ .messageText{fill:rgb(26, 28, 31);stroke:none;}#chatgpt-mermaid-_r_aiv_ .labelBox{stroke:rgba(26, 28, 31, 0.08);fill:rgb(255, 255, 255);filter:none;}#chatgpt-mermaid-_r_aiv_ .labelText,#chatgpt-mermaid-_r_aiv_ .labelText>tspan{fill:rgb(26, 28, 31);stroke:none;}#chatgpt-mermaid-_r_aiv_ .loopText,#chatgpt-mermaid-_r_aiv_ .loopText>tspan{fill:rgb(26, 28, 31);stroke:none;}#chatgpt-mermaid-_r_aiv_ .sectionTitle,#chatgpt-mermaid-_r_aiv_ .sectionTitle>tspan{fill:rgb(26, 28, 31);stroke:none;}#chatgpt-mermaid-_r_aiv_ .loopLine{stroke-width:2px;stroke-dasharray:2,2;stroke:rgba(26, 28, 31, 0.08);fill:rgba(26, 28, 31, 0.08);}#chatgpt-mermaid-_r_aiv_ .note{stroke:rgb(107, 198, 127);fill:rgba(255, 255, 255, 0.9607843137254902);}#chatgpt-mermaid-_r_aiv_ .noteText,#chatgpt-mermaid-_r_aiv_ .noteText>tspan{fill:rgb(26, 28, 31);stroke:none;font-weight:normal;}#chatgpt-mermaid-_r_aiv_ .activation0{fill:rgba(255, 255, 255, 0.9607843137254902);stroke:hsla(0, 0%, 90%, 0.9607843137254902);}#chatgpt-mermaid-_r_aiv_ .activation1{fill:rgba(255, 255, 255, 0.9607843137254902);stroke:hsla(0, 0%, 90%, 0.9607843137254902);}#chatgpt-mermaid-_r_aiv_ .activation2{fill:rgba(255, 255, 255, 0.9607843137254902);stroke:hsla(0, 0%, 90%, 0.9607843137254902);}#chatgpt-mermaid-_r_aiv_ .actorPopupMenu{position:absolute;}#chatgpt-mermaid-_r_aiv_ .actorPopupMenuPanel{position:absolute;fill:rgb(224, 237, 254);box-shadow:0px 8px 16px 0px rgba(0,0,0,0.2);filter:drop-shadow(3px 5px 2px rgb(0 0 0 / 0.4));}#chatgpt-mermaid-_r_aiv_ .actor-man circle,#chatgpt-mermaid-_r_aiv_ line{fill:rgb(224, 237, 254);stroke-width:2px;}#chatgpt-mermaid-_r_aiv_ g rect.rect{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));stroke:rgb(83, 154, 248);}#chatgpt-mermaid-_r_aiv_ .node .neo-node{stroke:rgb(83, 154, 248);}#chatgpt-mermaid-_r_aiv_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_aiv_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_aiv_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_aiv_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aiv_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_aiv_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_aiv_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_aiv_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aiv_ [data-look="neo"].node .neo-line path{stroke:rgb(83, 154, 248);filter:none;}#chatgpt-mermaid-_r_aiv_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_aiv_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aiv_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_aiv_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_aiv_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aiv_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_aiv_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_aiv_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}g = func()返回生成器对象，暂不执行函数体next(g)yield 1，暂停next(g)yield 2，暂停next(g)yield 3，暂停next(g)StopIteration

可以暂时将 `yield` 理解为一个**具有暂停和恢复能力的 return**。

---

## 4. 生成器如何保留执行状态？

这是理解生成器最关键的地方。

```
def counter():
    i = 0

    while i < 3:
        yield i
        i += 1
```

调用：

```
g = counter()

print(next(g))  # 0
print(next(g))  # 1
print(next(g))  # 2
```

为什么每次调用 `next(g)` 时，`i` 不会重新初始化为 0？

因为生成器对象保存了函数暂停时的执行状态。

|操作|执行内容|返回结果|暂停时的 i|
|---|---|---|---|
|`g = counter()`|创建生成器|生成器对象|尚未初始化|
|`next(g)`|初始化 i，执行 yield|0|0|
|`next(g)`|i 加 1，执行 yield|1|1|
|`next(g)`|i 加 1，执行 yield|2|2|
|`next(g)`|i 加 1，退出循环|StopIteration|执行结束|

尤其注意下面两行的执行顺序。

```
yield i
i += 1
```

第一次调用 `next(g)` 时，执行到 `yield i` 就已经暂停了。

**直到第二次调用 `next(g)`，才会执行 `i += 1`。**

---

## 5. 为什么生成器可以使用 for 循环？

前面我们使用 `next()` 手动获取数据。

```
g = counter()

print(next(g))
print(next(g))
print(next(g))
```

实际上也可以直接使用 `for`。

```
g = counter()

for num in g:
    print(num)
```

输出：

```
0
1
2
```

因为生成器本身就是一个迭代器，实现了迭代器协议。

上述 `for` 循环在逻辑上等价于：

```
g = counter()
iterator = iter(g)

while True:
    try:
        num = next(iterator)
    except StopIteration:
        break

    print(num)
```

`for` 循环自动完成了三件事：

1. 通过 `iter()` 获取迭代器。
2. 通过 `next()` 不断获取下一个元素。
3. 捕获 `StopIteration`，结束循环。

因此平时使用生成器时，通常不需要自己调用 `next()`。

---

## 6. 可迭代对象、迭代器和生成器的关系

这三个概念很容易混淆。

### 6.1 可迭代对象（Iterable）

能够通过 `iter()` 获取迭代器的对象。

例如：

```
data = [1, 2, 3]
```

可以使用：

```
for x in data:
    print(x)
```

但是不能直接使用：

```
next(data)  # TypeError
```

因为列表本身不是迭代器。

### 6.2 迭代器（Iterator）

能够通过 `next()` 逐个提供数据的对象。

```
data = [1, 2, 3]

it = iter(data)

print(next(it))  # 1
print(next(it))  # 2
print(next(it))  # 3
```

迭代器会记录当前遍历的位置。

### 6.3 生成器（Generator）

Python 提供的一种创建迭代器的简便方式。

```
def generate():
    yield 1
    yield 2
    yield 3

g = generate()

print(next(g))  # 1
print(next(g))  # 2
print(next(g))  # 3
```

三者的包含关系为：

**生成器 ⊂ 迭代器 ⊂ 可迭代对象**

|特性|列表|列表迭代器|生成器|
|---|---|---|---|
|可以使用 `for`|✅|✅|✅|
|可以使用 `iter()`|✅|✅|✅|
|可以使用 `next()`|❌|✅|✅|
|记录遍历位置|❌|✅|✅|
|支持暂停函数执行|❌|❌|✅|
|可以从头重复遍历同一对象|✅|❌|❌|

---

## 7. 生成器表达式

除了使用 `yield`，还可以通过生成器表达式创建生成器。

你应该已经接触过列表推导式。

```
nums = [i ** 2 for i in range(5)]

print(nums)
```

输出：

```
[0, 1, 4, 9, 16]
```

将方括号改成圆括号，就变成了生成器表达式。

```
nums = (i ** 2 for i in range(5))

print(nums)
```

输出类似：

```
<generator object <genexpr> at 0x...>
```

使用：

```
print(next(nums))  # 0
print(next(nums))  # 1
print(next(nums))  # 4
```

它在这个例子中等价于：

```
def generate():
    for i in range(5):
        yield i ** 2

nums = generate()
```

### 列表推导式与生成器表达式对比

|特性|列表推导式|生成器表达式|
|---|---|---|
|语法|`[x for x in data]`|`(x for x in data)`|
|计算时机|创建时计算全部元素|按需计算元素|
|额外内存开销|通常 O(n)|简单场景下 O(1)|
|下标访问|支持|不支持|
|`len()`|支持|不支持|
|重复遍历|支持|不支持|

例如，计算 100 万个数字的平方和。

```
# 列表推导式
result = sum([i ** 2 for i in range(1000000)])

# 生成器表达式
result = sum(i ** 2 for i in range(1000000))
```

第二种方式可以避免构建庞大的中间列表。

---

## 8. 生成器的实际应用场景

### 8.1 读取大型文件

假设有一个 100GB 的 JSONL 文件，需要逐条进行数据质量检测。

普通写法：

```
import json

def load_data(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]
```

这会尝试将全部解析结果存入内存。

使用生成器：

```
import json

def load_data(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            yield json.loads(line)
```

调用：

```
for record in load_data("dataset.jsonl"):
    check_quality(record)
```

每次读取一行、解析一行、检测一行。

即使文件很大，只要单条记录能够放入内存，且后续处理不持续积累数据，就可以保持较低的内存占用。

### 8.2 构建无限序列

```
def counter():
    i = 0

    while True:
        yield i
        i += 1
```

调用：

```
g = counter()

print(next(g))  # 0
print(next(g))  # 1
print(next(g))  # 2
```

虽然函数内部存在无限循环，但每次遇到 `yield` 都会暂停，因此可以按需获取数据。

### 8.3 PyTorch 中的批量数据加载

结合你之前学习的 PyTorch，可以用生成器简单模拟 `DataLoader` 的分批功能。

```
def batch_loader(dataset, batch_size):
    for i in range(0, len(dataset), batch_size):
        yield dataset[i:i + batch_size]
```

使用：

```
dataset = list(range(10))

loader = batch_loader(dataset, batch_size=3)

for batch in loader:
    print(batch)
```

输出：

```
[0, 1, 2]
[3, 4, 5]
[6, 7, 8]
[9]
```

是不是和之前训练模型时的代码很像？

```
for X, y in train_dataloader:
    y_pred = model(X)
    loss = loss_fn(y_pred, y)
```

每次循环获取一个 batch，处理完成后再获取下一个。

当然，PyTorch 的 `DataLoader` 本身是可迭代对象，还支持采样、多进程、预取等功能，这里的生成器仅用于模拟分批迭代机制。

---

## 9. 生成器需要注意的问题

### 9.1 生成器只能被消耗一次

```
g = (i for i in range(3))

print(list(g))
print(list(g))
```

输出：

```
[0, 1, 2]
[]
```

第一次已经将生成器中的数据全部取完了。

如果需要重新遍历，就需要重新创建生成器对象。

### 9.2 生成器函数可以重复调用

```
def generate():
    for i in range(3):
        yield i

g1 = generate()
g2 = generate()

print(next(g1))  # 0
print(next(g1))  # 1
print(next(g2))  # 0
```

每次调用生成器函数，都会创建一个新的生成器对象，各自拥有独立的执行状态。

### 9.3 生成器中也可以使用 return

```
def generate():
    yield 1
    yield 2
    return
    yield 3
```

```
print(list(generate()))
```

输出：

```
[1, 2]
```

生成器中的 `return` 用于终止生成器。

即使写成 `return 100`，这个值也不会作为普通迭代元素被 `for` 获取，它会成为 `StopIteration` 异常的 `value` 属性。

---

## 10. 总结

||普通函数|生成器函数|
|---|---|---|
|核心关键字|`return`|`yield`|
|调用函数时|立即执行函数体|创建生成器对象|
|返回数据方式|一次返回|可以多次产出|
|执行状态|返回后本次调用结束|暂停时保留|
|恢复执行|不支持|`next()`|
|适用场景|一次性获取结果|按需获取一系列结果|

生成器最核心的两个特点：

- **惰性求值**：什么时候需要数据，什么时候计算。
- **状态保留**：执行到 `yield` 时暂停，下次从暂停的位置继续执行。

另外，结合你之前学习的 Python 上下文管理器和装饰器，其实三者之间还有联系。例如：

```
from contextlib import contextmanager

@contextmanager
def my_context():
    print("进入上下文")
    try:
        yield
    finally:
        print("退出上下文")
```

这里就同时使用了**装饰器、生成器和上下文管理器**，利用生成器能够暂停和恢复执行的特性，将 `with` 代码块前后的操作组织在同一个函数中。