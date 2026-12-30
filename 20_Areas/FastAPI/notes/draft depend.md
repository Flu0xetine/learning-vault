
# 第 10 章 依赖注入（Dependency Injection）

本章只学习依赖注入的核心机制，使用简单的计算函数和模型推理场景进行说明，暂时跳过用户系统、数据库和身份认证。

## 10.1 依赖注入面向什么需求？

假设我们有两个接口，它们都需要对输入的两个数字进行相同的预处理。

```
from fastapi import FastAPI

app = FastAPI()


@app.get("/add")
def add(a: int, b: int):
    a = abs(a)
    b = abs(b)

    return a + b


@app.get("/multiply")
def multiply(a: int, b: int):
    a = abs(a)
    b = abs(b)

    return a * b
```

我们可以将重复的逻辑抽取为一个公共函数。

```
def preprocess(a: int, b: int):
    return abs(a), abs(b)


@app.get("/add")
def add(a: int, b: int):
    a, b = preprocess(a, b)
    return a + b


@app.get("/multiply")
def multiply(a: int, b: int):
    a, b = preprocess(a, b)
    return a * b
```

这样已经实现了代码复用。

但仍然存在两个重复操作：

- 每个接口都需要声明 `a` 和 `b` 两个请求参数。
- 每个接口都需要主动调用 `preprocess()`。

我们能否让 FastAPI 自动完成这些操作，并直接将预处理后的结果传递给接口函数？

这就是依赖注入可以解决的问题。

---

## 10.2 使用 Depends()

```
from fastapi import FastAPI, Depends

app = FastAPI()


# 定义依赖函数
def preprocess(a: int, b: int):
    return abs(a), abs(b)


@app.get("/add")
def add(data=Depends(preprocess)):
    a, b = data
    return a + b


@app.get("/multiply")
def multiply(data=Depends(preprocess)):
    a, b = data
    return a * b
```

访问：

```
GET /add?a=-3&b=5
```

返回：

```
8
```

访问：

```
GET /multiply?a=-3&b=5
```

返回：

```
15
```

重点关注这一行：

```
def add(data=Depends(preprocess)):
```

它告诉 FastAPI：

**执行 `add()` 之前，先执行 `preprocess()`，并将其返回值赋给参数 `data`。**

---

## 10.3 FastAPI 在背后做了什么？

这里可能有一个疑问。

```
def preprocess(a: int, b: int):
    return abs(a), abs(b)
```

我们既没有手动调用 `preprocess()`，也没有给它传递参数，那么它的参数从哪里来？

答案是之前学习的 **FastAPI 参数解析机制同样适用于依赖函数**。

当收到请求：

```
GET /add?a=-3&b=5
```

FastAPI 会执行以下流程。

#chatgpt-mermaid-_r_gmh_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(255, 255, 255);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_gmh_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_gmh_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_gmh_ .error-icon{fill:rgba(255, 255, 255, 0.03137254901960784);}#chatgpt-mermaid-_r_gmh_ .error-text{fill:rgb(255, 255, 255);stroke:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gmh_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_gmh_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_gmh_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_gmh_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_gmh_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_gmh_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_gmh_ .marker{fill:rgba(255, 255, 255, 0.4980392156862745);stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_gmh_ .marker.cross{stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_gmh_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-_r_gmh_ p{margin:0;}#chatgpt-mermaid-_r_gmh_ .label{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gmh_ .cluster-label text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gmh_ .cluster-label span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gmh_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_gmh_ .label text,#chatgpt-mermaid-_r_gmh_ span{fill:rgb(255, 255, 255);color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gmh_ .node rect,#chatgpt-mermaid-_r_gmh_ .node circle,#chatgpt-mermaid-_r_gmh_ .node ellipse,#chatgpt-mermaid-_r_gmh_ .node polygon,#chatgpt-mermaid-_r_gmh_ .node path{fill:rgb(26, 40, 61);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-_r_gmh_ .rough-node .label text,#chatgpt-mermaid-_r_gmh_ .node .label text,#chatgpt-mermaid-_r_gmh_ .image-shape .label,#chatgpt-mermaid-_r_gmh_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_gmh_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_gmh_ .rough-node .label,#chatgpt-mermaid-_r_gmh_ .node .label,#chatgpt-mermaid-_r_gmh_ .image-shape .label,#chatgpt-mermaid-_r_gmh_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_gmh_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_gmh_ .root .anchor path{fill:rgba(255, 255, 255, 0.4980392156862745)!important;stroke-width:0;stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_gmh_ .arrowheadPath{fill:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_gmh_ .edgePath .path{stroke:rgba(255, 255, 255, 0.4980392156862745);stroke-width:1px;}#chatgpt-mermaid-_r_gmh_ .flowchart-link{stroke:rgba(255, 255, 255, 0.4980392156862745);fill:none;}#chatgpt-mermaid-_r_gmh_ .edgeLabel{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_gmh_ .edgeLabel p{background-color:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_gmh_ .edgeLabel rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_gmh_ .labelBkg{background-color:rgba(24, 24, 24, 0.5);}#chatgpt-mermaid-_r_gmh_ .cluster rect{fill:rgba(255, 255, 255, 0.03137254901960784);stroke:rgba(255, 255, 255, 0.082);stroke-width:1px;}#chatgpt-mermaid-_r_gmh_ .cluster text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gmh_ .cluster span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gmh_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:12px;background:rgba(255, 255, 255, 0.03137254901960784);border:1px solid rgba(255, 255, 255, 0.082);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_gmh_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gmh_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_gmh_ .icon-shape,#chatgpt-mermaid-_r_gmh_ .image-shape{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_gmh_ .icon-shape p,#chatgpt-mermaid-_r_gmh_ .image-shape p{background-color:rgba(24, 24, 24, 1);padding:2px;}#chatgpt-mermaid-_r_gmh_ .icon-shape .label rect,#chatgpt-mermaid-_r_gmh_ .image-shape .label rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_gmh_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_gmh_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_gmh_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-_r_gmh_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_gmh_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_gmh_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_gmh_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_gmh_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_gmh_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_gmh_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_gmh_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_gmh_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-_r_gmh_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_gmh_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_gmh_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_gmh_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_gmh_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_gmh_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_gmh_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_gmh_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_gmh_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_gmh_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_gmh_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_gmh_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-_r_gmh_ .node rect,#chatgpt-mermaid-_r_gmh_ .node circle,#chatgpt-mermaid-_r_gmh_ .node ellipse,#chatgpt-mermaid-_r_gmh_ .node polygon,#chatgpt-mermaid-_r_gmh_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_gmh_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_gmh_ .mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_gmh_ .edgePaths .flowchart-link{stroke:rgba(255, 255, 255, 0.498);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_gmh_ .marker{fill:rgba(255, 255, 255, 0.498);stroke:rgba(255, 255, 255, 0.498);}#chatgpt-mermaid-_r_gmh_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}收到请求匹配 add 接口发现 Depends 依赖解析 preprocess 所需参数a = -3，b = 5执行 preprocess(-3, 5)得到元组 (3, 5)执行 add(data=(3, 5))返回 8

可以将其近似理解为 FastAPI 自动执行了以下代码：

```
# 从请求中提取并校验参数
a = -3
b = 5

# 调用依赖函数
data = preprocess(a, b)

# 将依赖函数的返回值传递给接口函数
result = add(data=data)
```

这里就体现了依赖注入中两个词的含义。

- **依赖（Dependency）**：`add()` 需要 `preprocess()` 提供的计算结果。
- **注入（Injection）**：FastAPI 负责获取这个结果，并将它传递给 `add()`。

---

## 10.4 Depends() 的两种写法

### 写法一：使用默认值

```
@app.get("/add")
def add(data: tuple[int, int] = Depends(preprocess)):
    a, b = data
    return a + b
```

### 写法二：使用 Annotated（推荐）

```
from typing import Annotated


@app.get("/add")
def add(
    data: Annotated[tuple[int, int], Depends(preprocess)]
):
    a, b = data
    return a + b
```

对于 FastAPI 的依赖注入，两种写法都能达到相同的目的。

第二种写法将参数类型与 FastAPI 的依赖声明组织在一起。

```
Annotated[tuple[int, int], Depends(preprocess)]
```

|组成部分|含义|
|---|---|
|`tuple[int, int]`|参数预期的 Python 类型|
|`Depends(preprocess)`|参数值的获取方式|

需要注意，FastAPI 通常不会根据这里的 `tuple[int, int]` 再次校验依赖函数的返回值，因此依赖函数自身需要保证返回结果符合预期。

> 外部知识：[Python Annotated](https://docs.python.org/3/library/typing.html#typing.Annotated)

### 进一步简化

如果多个接口需要相同的依赖，可以定义类型别名。

```
ProcessedData = Annotated[
    tuple[int, int],
    Depends(preprocess)
]


@app.get("/add")
def add(data: ProcessedData):
    a, b = data
    return a + b


@app.get("/multiply")
def multiply(data: ProcessedData):
    a, b = data
    return a * b
```

这样就连依赖声明也可以复用了。

---

## 10.5 将 Depends 纳入之前的参数解析机制

实际上，可以把依赖注入与前面学习的参数声明方式放在一起理解。

```
from typing import Annotated
from fastapi import Query, Header, Body, Depends
```

```
a: Annotated[int, Query()]
```

从查询参数中获取 `a`。

```
b: Annotated[str, Header()]
```

从请求头中获取 `b`。

```
c: Annotated[int, Body()]
```

从请求体中获取 `c`。

```
d: Annotated[int, Depends(get_value)]
```

通过调用 `get_value()` 获取 `d`。

|参数声明|参数值的来源|
|---|---|
|`Path()`|URL 路径|
|`Query()`|查询参数|
|`Body()`|请求体|
|`Header()`|请求头|
|`Cookie()`|Cookie|
|`File()`|上传文件|
|`Depends()`|可调用对象的返回值|

**从参数解析的角度看，`Depends()` 为 FastAPI 增加了一种获取函数参数值的方式。**

而依赖函数本身又可以使用上述所有参数声明方式。

例如：

```
def preprocess(
    a: Annotated[int, Query(gt=0)],
    b: Annotated[int, Query(gt=0)]
):
    return a, b
```

FastAPI 会自动完成：

- 从查询参数中获取 `a` 和 `b`。
- 将其转换为整数。
- 校验是否大于 0。
- 执行依赖函数。
- 将返回结果注入接口函数。
- 将依赖函数所需的请求参数加入自动接口文档。

---

## 10.6 在模型推理中的应用

假设我们已经加载好了一个模型。

```
model = load_model()
```

现在有多个接口需要使用这个模型。

可以定义一个依赖函数。

```
def get_model():
    return model
```

然后在不同的接口中注入模型。

```
@app.post("/predict")
def predict(data: list[float], model=Depends(get_model)):
    return model.predict(data)


@app.get("/model-info")
def model_info(model=Depends(get_model)):
    return {"name": model.name}
```

这里使用的是示意性的模型接口，实际 PyTorch 模型的调用方式将在部署实战中介绍。

需要注意：

```
def get_model():
    return model
```

与下面这种写法存在很大的区别。

```
def get_model():
    return load_model()
```

|写法|执行效果|
|---|---|
|`return model`|返回已经加载的模型|
|`return load_model()`|默认每个使用该依赖的新请求都会重新加载模型|

`Depends()` 负责调用依赖和传递结果，不会自动将模型变成全局单例。

模型应该在什么时候加载、存在哪里、什么时候释放，将由后续的 `lifespan` 和 `app.state` 解决。

---

## 10.7 普通函数调用与依赖注入的区别

|对比项|普通函数调用|依赖注入|
|---|---|---|
|函数由谁调用|开发者|FastAPI|
|参数由谁传递|开发者|FastAPI|
|自动解析请求参数|需要在接口中声明|支持在依赖函数中声明|
|自动生成依赖参数文档|不会自动分析普通调用|支持|
|同一请求内复用计算结果|手动管理|默认支持依赖缓存|
|测试时替换依赖|手动实现|支持 `dependency_overrides`|
|资源释放管理|手动实现|支持 `yield`|

对于简单的业务计算，直接调用普通函数通常就足够了。

当公共逻辑涉及请求参数解析、资源获取、统一校验或者测试替换时，依赖注入会更加方便。

---

## 10.8 本章总结

记住下面这一段代码即可。

```
from fastapi import FastAPI, Depends
from typing import Annotated

app = FastAPI()


# 定义依赖函数
def get_value(x: int):
    return x * 2


# 声明依赖
@app.get("/calculate")
def calculate(
    value: Annotated[int, Depends(get_value)]
):
    return value + 1
```

请求：

```
GET /calculate?x=3
```

执行过程：

1. FastAPI 从请求中获取 `x=3`。
2. 调用 `get_value(3)`，得到 `6`。
3. 调用 `calculate(value=6)`。
4. 返回 `7`。

特别注意：

```
Depends(get_value)    # 传递函数对象
```

而不是：

```
Depends(get_value())  # 立即执行函数
```

FastAPI 需要获得函数对象，才能在处理请求时解析它的参数并调用它。

官方教程：[FastAPI — Dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/?utm_source=chatgpt.com)

---

下一章我们精简依赖注入的进阶内容，只介绍三个比较实用的机制。

- **依赖缓存**：同一个请求中，多次依赖同一个函数，会重复执行吗？
- **`yield` 依赖**：如何在接口执行前获取资源，执行后释放资源？
- **依赖替换**：如何在测试时使用一个假模型替换真实模型？

之后跳过用户认证系统，直接进入路由模块化。

# 第 11 章 依赖注入进阶

上一章我们已经了解了依赖注入的基本原理。

本章只介绍三个实用的功能。

|功能|解决的问题|
|---|---|
|依赖缓存|如何避免重复执行相同的依赖函数|
|`yield` 依赖|如何自动管理资源的获取与释放|
|依赖替换|如何在测试时临时替换依赖函数|

## 11.1 依赖缓存（Dependency Cache）

### 11.1.1 需求背景

假设有一个依赖函数负责读取数据。

```
from fastapi import FastAPI, Depends

app = FastAPI()


def get_data():
    print("正在读取数据")
    return [1, 2, 3]
```

现在有两个函数分别负责计算数据的总和与最大值。

```
def get_sum(data=Depends(get_data)):
    return sum(data)


def get_max(data=Depends(get_data)):
    return max(data)
```

最后定义一个接口，同时获取这两个计算结果。

```
@app.get("/calculate")
def calculate(
    total=Depends(get_sum),
    maximum=Depends(get_max)
):
    return {
        "sum": total,
        "max": maximum
    }
```

此时形成了如下依赖关系。

#chatgpt-mermaid-_r_guq_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(255, 255, 255);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_guq_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_guq_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_guq_ .error-icon{fill:rgba(255, 255, 255, 0.03137254901960784);}#chatgpt-mermaid-_r_guq_ .error-text{fill:rgb(255, 255, 255);stroke:rgb(255, 255, 255);}#chatgpt-mermaid-_r_guq_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_guq_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_guq_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_guq_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_guq_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_guq_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_guq_ .marker{fill:rgba(255, 255, 255, 0.4980392156862745);stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_guq_ .marker.cross{stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_guq_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-_r_guq_ p{margin:0;}#chatgpt-mermaid-_r_guq_ .label{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_guq_ .cluster-label text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_guq_ .cluster-label span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_guq_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_guq_ .label text,#chatgpt-mermaid-_r_guq_ span{fill:rgb(255, 255, 255);color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_guq_ .node rect,#chatgpt-mermaid-_r_guq_ .node circle,#chatgpt-mermaid-_r_guq_ .node ellipse,#chatgpt-mermaid-_r_guq_ .node polygon,#chatgpt-mermaid-_r_guq_ .node path{fill:rgb(26, 40, 61);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-_r_guq_ .rough-node .label text,#chatgpt-mermaid-_r_guq_ .node .label text,#chatgpt-mermaid-_r_guq_ .image-shape .label,#chatgpt-mermaid-_r_guq_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_guq_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_guq_ .rough-node .label,#chatgpt-mermaid-_r_guq_ .node .label,#chatgpt-mermaid-_r_guq_ .image-shape .label,#chatgpt-mermaid-_r_guq_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_guq_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_guq_ .root .anchor path{fill:rgba(255, 255, 255, 0.4980392156862745)!important;stroke-width:0;stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_guq_ .arrowheadPath{fill:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_guq_ .edgePath .path{stroke:rgba(255, 255, 255, 0.4980392156862745);stroke-width:1px;}#chatgpt-mermaid-_r_guq_ .flowchart-link{stroke:rgba(255, 255, 255, 0.4980392156862745);fill:none;}#chatgpt-mermaid-_r_guq_ .edgeLabel{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_guq_ .edgeLabel p{background-color:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_guq_ .edgeLabel rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_guq_ .labelBkg{background-color:rgba(24, 24, 24, 0.5);}#chatgpt-mermaid-_r_guq_ .cluster rect{fill:rgba(255, 255, 255, 0.03137254901960784);stroke:rgba(255, 255, 255, 0.082);stroke-width:1px;}#chatgpt-mermaid-_r_guq_ .cluster text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_guq_ .cluster span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_guq_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:12px;background:rgba(255, 255, 255, 0.03137254901960784);border:1px solid rgba(255, 255, 255, 0.082);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_guq_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_guq_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_guq_ .icon-shape,#chatgpt-mermaid-_r_guq_ .image-shape{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_guq_ .icon-shape p,#chatgpt-mermaid-_r_guq_ .image-shape p{background-color:rgba(24, 24, 24, 1);padding:2px;}#chatgpt-mermaid-_r_guq_ .icon-shape .label rect,#chatgpt-mermaid-_r_guq_ .image-shape .label rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_guq_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_guq_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_guq_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-_r_guq_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_guq_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_guq_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_guq_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_guq_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_guq_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_guq_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_guq_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_guq_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-_r_guq_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_guq_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_guq_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_guq_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_guq_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_guq_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_guq_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_guq_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_guq_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_guq_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_guq_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_guq_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-_r_guq_ .node rect,#chatgpt-mermaid-_r_guq_ .node circle,#chatgpt-mermaid-_r_guq_ .node ellipse,#chatgpt-mermaid-_r_guq_ .node polygon,#chatgpt-mermaid-_r_guq_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_guq_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_guq_ .mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_guq_ .edgePaths .flowchart-link{stroke:rgba(255, 255, 255, 0.498);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_guq_ .marker{fill:rgba(255, 255, 255, 0.498);stroke:rgba(255, 255, 255, 0.498);}#chatgpt-mermaid-_r_guq_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}calculateget_sumget_maxget_data

这里顺便引入了一个概念，叫作**子依赖（Sub-dependency）**。

依赖函数本身也可以依赖其他函数，FastAPI 会递归地解析这些依赖关系。

现在有一个问题：

`get_sum()` 和 `get_max()` 都依赖 `get_data()`，那么一次请求中，`get_data()` 会执行几次？

### 11.1.2 默认缓存机制

答案是 **一次**。

访问：

```
GET /calculate
```

服务端输出：

```
正在读取数据
```

客户端收到：

```
{
    "sum": 6,
    "max": 3
}
```

FastAPI 默认会在同一次请求中缓存相同依赖的计算结果。

其执行过程可以近似理解为：

```
data = get_data()

total = get_sum(data=data)
maximum = get_max(data=data)

result = calculate(
    total=total,
    maximum=maximum
)
```

这样就避免了重复读取数据。[FastAPI](https://fastapi.tiangolo.com/tutorial/dependencies/sub-dependencies/?utm_source=chatgpt.com)

### 11.1.3 缓存的作用范围

需要特别注意，默认依赖缓存的作用范围是**一次请求**。

#chatgpt-mermaid-_r_gvk_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(255, 255, 255);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_gvk_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_gvk_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_gvk_ .error-icon{fill:rgba(255, 255, 255, 0.03137254901960784);}#chatgpt-mermaid-_r_gvk_ .error-text{fill:rgb(255, 255, 255);stroke:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gvk_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_gvk_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_gvk_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_gvk_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_gvk_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_gvk_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_gvk_ .marker{fill:rgba(255, 255, 255, 0.4980392156862745);stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_gvk_ .marker.cross{stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_gvk_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-_r_gvk_ p{margin:0;}#chatgpt-mermaid-_r_gvk_ .label{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gvk_ .cluster-label text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gvk_ .cluster-label span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gvk_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_gvk_ .label text,#chatgpt-mermaid-_r_gvk_ span{fill:rgb(255, 255, 255);color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gvk_ .node rect,#chatgpt-mermaid-_r_gvk_ .node circle,#chatgpt-mermaid-_r_gvk_ .node ellipse,#chatgpt-mermaid-_r_gvk_ .node polygon,#chatgpt-mermaid-_r_gvk_ .node path{fill:rgb(26, 40, 61);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-_r_gvk_ .rough-node .label text,#chatgpt-mermaid-_r_gvk_ .node .label text,#chatgpt-mermaid-_r_gvk_ .image-shape .label,#chatgpt-mermaid-_r_gvk_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_gvk_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_gvk_ .rough-node .label,#chatgpt-mermaid-_r_gvk_ .node .label,#chatgpt-mermaid-_r_gvk_ .image-shape .label,#chatgpt-mermaid-_r_gvk_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_gvk_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_gvk_ .root .anchor path{fill:rgba(255, 255, 255, 0.4980392156862745)!important;stroke-width:0;stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_gvk_ .arrowheadPath{fill:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_gvk_ .edgePath .path{stroke:rgba(255, 255, 255, 0.4980392156862745);stroke-width:1px;}#chatgpt-mermaid-_r_gvk_ .flowchart-link{stroke:rgba(255, 255, 255, 0.4980392156862745);fill:none;}#chatgpt-mermaid-_r_gvk_ .edgeLabel{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_gvk_ .edgeLabel p{background-color:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_gvk_ .edgeLabel rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_gvk_ .labelBkg{background-color:rgba(24, 24, 24, 0.5);}#chatgpt-mermaid-_r_gvk_ .cluster rect{fill:rgba(255, 255, 255, 0.03137254901960784);stroke:rgba(255, 255, 255, 0.082);stroke-width:1px;}#chatgpt-mermaid-_r_gvk_ .cluster text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gvk_ .cluster span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gvk_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:12px;background:rgba(255, 255, 255, 0.03137254901960784);border:1px solid rgba(255, 255, 255, 0.082);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_gvk_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_gvk_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_gvk_ .icon-shape,#chatgpt-mermaid-_r_gvk_ .image-shape{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_gvk_ .icon-shape p,#chatgpt-mermaid-_r_gvk_ .image-shape p{background-color:rgba(24, 24, 24, 1);padding:2px;}#chatgpt-mermaid-_r_gvk_ .icon-shape .label rect,#chatgpt-mermaid-_r_gvk_ .image-shape .label rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_gvk_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_gvk_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_gvk_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-_r_gvk_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_gvk_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_gvk_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_gvk_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_gvk_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_gvk_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_gvk_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_gvk_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_gvk_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-_r_gvk_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_gvk_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_gvk_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_gvk_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_gvk_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_gvk_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_gvk_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_gvk_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_gvk_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_gvk_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_gvk_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_gvk_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-_r_gvk_ .node rect,#chatgpt-mermaid-_r_gvk_ .node circle,#chatgpt-mermaid-_r_gvk_ .node ellipse,#chatgpt-mermaid-_r_gvk_ .node polygon,#chatgpt-mermaid-_r_gvk_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_gvk_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_gvk_ .mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_gvk_ .edgePaths .flowchart-link{stroke:rgba(255, 255, 255, 0.498);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_gvk_ .marker{fill:rgba(255, 255, 255, 0.498);stroke:rgba(255, 255, 255, 0.498);}#chatgpt-mermaid-_r_gvk_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}第一次请求执行 get_data缓存结果get_sumget_max第二次请求重新执行 get_data缓存结果get_sumget_max

|请求次数|每次请求中的依赖次数|`get_data()` 实际执行总次数|
|---|--:|--:|
|1|2|1|
|2|2|2|
|10|2|10|
|100|2|100|

因此，不能依靠默认的依赖缓存实现模型在整个服务运行期间只加载一次。

### 11.1.4 关闭依赖缓存

如果希望某个依赖每次被解析时都重新执行，可以设置：

```
Depends(get_data, use_cache=False)
```

例如：

```
def get_sum(data=Depends(get_data)):
    return sum(data)


def get_max(data=Depends(get_data, use_cache=False)):
    return max(data)
```

按照上面接口声明的执行顺序，`get_max` 会跳过已有的缓存，重新调用 `get_data()`。

---

## 11.2 使用 yield 管理资源

### 11.2.1 需求背景

假设一个接口需要读取文件。

通常需要经历三个步骤：

1. 打开文件。
2. 使用文件。
3. 关闭文件。

如果使用上一章的依赖注入：

```
def get_file():
    f = open("data.txt", "r", encoding="utf-8")
    return f


@app.get("/read")
def read_file(f=Depends(get_file)):
    return {"content": f.read()}
```

这里存在一个问题。

`get_file()` 返回文件对象之后，函数就已经结束了。

那么谁负责关闭文件？

我们当然可以在接口函数中手动关闭，但是这样每一个使用该依赖的接口都需要自行处理资源释放。

FastAPI 为此提供了基于 `yield` 的依赖管理机制。

### 11.2.2 基本使用

```
def get_file():

    # 获取资源
    f = open("data.txt", "r", encoding="utf-8")

    try:
        # 将资源提供给接口函数
        yield f

    finally:
        # 释放资源
        f.close()
```

接口函数保持不变。

```
@app.get("/read")
def read_file(f=Depends(get_file)):
    return {"content": f.read()}
```

FastAPI 会自动管理这个生成器的执行过程。

#chatgpt-mermaid-_r_h0p_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(255, 255, 255);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_h0p_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_h0p_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_h0p_ .error-icon{fill:rgba(255, 255, 255, 0.03137254901960784);}#chatgpt-mermaid-_r_h0p_ .error-text{fill:rgb(255, 255, 255);stroke:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h0p_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_h0p_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_h0p_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_h0p_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_h0p_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_h0p_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_h0p_ .marker{fill:rgba(255, 255, 255, 0.4980392156862745);stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_h0p_ .marker.cross{stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_h0p_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-_r_h0p_ p{margin:0;}#chatgpt-mermaid-_r_h0p_ .label{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h0p_ .cluster-label text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h0p_ .cluster-label span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h0p_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_h0p_ .label text,#chatgpt-mermaid-_r_h0p_ span{fill:rgb(255, 255, 255);color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h0p_ .node rect,#chatgpt-mermaid-_r_h0p_ .node circle,#chatgpt-mermaid-_r_h0p_ .node ellipse,#chatgpt-mermaid-_r_h0p_ .node polygon,#chatgpt-mermaid-_r_h0p_ .node path{fill:rgb(26, 40, 61);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-_r_h0p_ .rough-node .label text,#chatgpt-mermaid-_r_h0p_ .node .label text,#chatgpt-mermaid-_r_h0p_ .image-shape .label,#chatgpt-mermaid-_r_h0p_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_h0p_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_h0p_ .rough-node .label,#chatgpt-mermaid-_r_h0p_ .node .label,#chatgpt-mermaid-_r_h0p_ .image-shape .label,#chatgpt-mermaid-_r_h0p_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_h0p_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_h0p_ .root .anchor path{fill:rgba(255, 255, 255, 0.4980392156862745)!important;stroke-width:0;stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_h0p_ .arrowheadPath{fill:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_h0p_ .edgePath .path{stroke:rgba(255, 255, 255, 0.4980392156862745);stroke-width:1px;}#chatgpt-mermaid-_r_h0p_ .flowchart-link{stroke:rgba(255, 255, 255, 0.4980392156862745);fill:none;}#chatgpt-mermaid-_r_h0p_ .edgeLabel{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_h0p_ .edgeLabel p{background-color:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_h0p_ .edgeLabel rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_h0p_ .labelBkg{background-color:rgba(24, 24, 24, 0.5);}#chatgpt-mermaid-_r_h0p_ .cluster rect{fill:rgba(255, 255, 255, 0.03137254901960784);stroke:rgba(255, 255, 255, 0.082);stroke-width:1px;}#chatgpt-mermaid-_r_h0p_ .cluster text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h0p_ .cluster span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h0p_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:12px;background:rgba(255, 255, 255, 0.03137254901960784);border:1px solid rgba(255, 255, 255, 0.082);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_h0p_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h0p_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_h0p_ .icon-shape,#chatgpt-mermaid-_r_h0p_ .image-shape{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_h0p_ .icon-shape p,#chatgpt-mermaid-_r_h0p_ .image-shape p{background-color:rgba(24, 24, 24, 1);padding:2px;}#chatgpt-mermaid-_r_h0p_ .icon-shape .label rect,#chatgpt-mermaid-_r_h0p_ .image-shape .label rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_h0p_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_h0p_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_h0p_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-_r_h0p_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_h0p_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_h0p_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_h0p_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_h0p_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_h0p_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_h0p_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_h0p_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_h0p_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-_r_h0p_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_h0p_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_h0p_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_h0p_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_h0p_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_h0p_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_h0p_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_h0p_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_h0p_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_h0p_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_h0p_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_h0p_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-_r_h0p_ .node rect,#chatgpt-mermaid-_r_h0p_ .node circle,#chatgpt-mermaid-_r_h0p_ .node ellipse,#chatgpt-mermaid-_r_h0p_ .node polygon,#chatgpt-mermaid-_r_h0p_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_h0p_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_h0p_ .mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_h0p_ .edgePaths .flowchart-link{stroke:rgba(255, 255, 255, 0.498);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_h0p_ .marker{fill:rgba(255, 255, 255, 0.498);stroke:rgba(255, 255, 255, 0.498);}#chatgpt-mermaid-_r_h0p_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}收到请求执行 get_file打开文件yield 返回文件对象执行 read_file发送响应继续执行依赖函数关闭文件

> Python 前置知识：[生成器](https://docs.python.org/zh-cn/3/tutorial/classes.html#generators)、[上下文管理器](https://docs.python.org/zh-cn/3/library/contextlib.html)。

### 11.2.3 更简洁的写法

由于文件对象本身支持上下文管理器，上述代码可以进一步简化。

```
def get_file():
    with open("data.txt", "r", encoding="utf-8") as f:
        yield f
```

FastAPI 负责管理依赖生成器，Python 的上下文管理器负责关闭文件。

### 11.2.4 return 与 yield 的区别

|对比项|`return` 依赖|`yield` 依赖|
|---|---|---|
|提供依赖值|支持|支持|
|提供值之后|函数结束|函数暂停|
|后续执行清理逻辑|无法通过已返回的函数继续执行|支持|
|适用场景|普通计算、获取已有对象|文件、连接、临时资源|

可以将 `yield` 依赖理解为：

```
def dependency():

    # 使用资源之前执行
    resource = acquire()

    try:
        yield resource

    finally:
        # 使用资源之后执行
        release(resource)
```

### 11.2.5 资源什么时候释放？

FastAPI 可以通过 `scope` 控制依赖的生命周期。

```
Depends(get_file, scope="function")
```

```
Depends(get_file, scope="request")
```

|scope|清理时机|
|---|---|
|`"function"`|接口函数执行结束后，发送响应之前|
|`"request"`|响应发送完成后，`yield` 依赖的默认行为|

例如，接口已经将整个文件读取到内存中：

```
@app.get("/read")
def read_file(
    f=Depends(get_file, scope="function")
):
    return {"content": f.read()}
```

此时响应发送阶段已经不需要访问文件，因此可以提前释放资源。

如果使用流式响应，发送响应过程中仍需要读取文件，就应该让文件保持打开状态直至响应发送完成。[FastAPI](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/?utm_source=chatgpt.com)

较新版本的 FastAPI 还提供了应用生命周期级别的依赖管理方式，后续结合 `lifespan` 再介绍。

---

## 11.3 依赖替换（Dependency Overrides）

### 11.3.1 需求背景

假设我们有一个模型推理接口。

```
def get_model():
    return real_model


@app.post("/predict")
def predict(
    data: list[float],
    model=Depends(get_model)
):
    return {"result": model(data)}
```

现在我们想测试这个接口，但真实模型可能：

- 需要占用大量显存。
- 加载时间较长。
- 需要额外下载模型权重。
- 当前测试环境中没有 GPU。

如果我们只关心接口能否正确接收数据、调用模型并返回结果，就可以临时使用一个简单的模拟模型。

### 11.3.2 定义替代依赖

```
def get_fake_model():

    def fake_model(data):
        return sum(data)

    return fake_model
```

通过 FastAPI 提供的 `dependency_overrides` 替换原有依赖。

```
app.dependency_overrides[get_model] = get_fake_model
```

此时接口函数无需任何修改。

```
@app.post("/predict")
def predict(
    data: list[float],
    model=Depends(get_model)
):
    return {"result": model(data)}
```

虽然代码中仍然写着 `Depends(get_model)`，FastAPI 实际执行的却是 `get_fake_model()`。

#chatgpt-mermaid-_r_h2m_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(255, 255, 255);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_h2m_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_h2m_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_h2m_ .error-icon{fill:rgba(255, 255, 255, 0.03137254901960784);}#chatgpt-mermaid-_r_h2m_ .error-text{fill:rgb(255, 255, 255);stroke:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h2m_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_h2m_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_h2m_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_h2m_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_h2m_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_h2m_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_h2m_ .marker{fill:rgba(255, 255, 255, 0.4980392156862745);stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_h2m_ .marker.cross{stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_h2m_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-_r_h2m_ p{margin:0;}#chatgpt-mermaid-_r_h2m_ .label{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h2m_ .cluster-label text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h2m_ .cluster-label span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h2m_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_h2m_ .label text,#chatgpt-mermaid-_r_h2m_ span{fill:rgb(255, 255, 255);color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h2m_ .node rect,#chatgpt-mermaid-_r_h2m_ .node circle,#chatgpt-mermaid-_r_h2m_ .node ellipse,#chatgpt-mermaid-_r_h2m_ .node polygon,#chatgpt-mermaid-_r_h2m_ .node path{fill:rgb(26, 40, 61);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-_r_h2m_ .rough-node .label text,#chatgpt-mermaid-_r_h2m_ .node .label text,#chatgpt-mermaid-_r_h2m_ .image-shape .label,#chatgpt-mermaid-_r_h2m_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_h2m_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_h2m_ .rough-node .label,#chatgpt-mermaid-_r_h2m_ .node .label,#chatgpt-mermaid-_r_h2m_ .image-shape .label,#chatgpt-mermaid-_r_h2m_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_h2m_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_h2m_ .root .anchor path{fill:rgba(255, 255, 255, 0.4980392156862745)!important;stroke-width:0;stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_h2m_ .arrowheadPath{fill:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_h2m_ .edgePath .path{stroke:rgba(255, 255, 255, 0.4980392156862745);stroke-width:1px;}#chatgpt-mermaid-_r_h2m_ .flowchart-link{stroke:rgba(255, 255, 255, 0.4980392156862745);fill:none;}#chatgpt-mermaid-_r_h2m_ .edgeLabel{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_h2m_ .edgeLabel p{background-color:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_h2m_ .edgeLabel rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_h2m_ .labelBkg{background-color:rgba(24, 24, 24, 0.5);}#chatgpt-mermaid-_r_h2m_ .cluster rect{fill:rgba(255, 255, 255, 0.03137254901960784);stroke:rgba(255, 255, 255, 0.082);stroke-width:1px;}#chatgpt-mermaid-_r_h2m_ .cluster text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h2m_ .cluster span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h2m_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:12px;background:rgba(255, 255, 255, 0.03137254901960784);border:1px solid rgba(255, 255, 255, 0.082);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_h2m_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_h2m_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_h2m_ .icon-shape,#chatgpt-mermaid-_r_h2m_ .image-shape{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_h2m_ .icon-shape p,#chatgpt-mermaid-_r_h2m_ .image-shape p{background-color:rgba(24, 24, 24, 1);padding:2px;}#chatgpt-mermaid-_r_h2m_ .icon-shape .label rect,#chatgpt-mermaid-_r_h2m_ .image-shape .label rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_h2m_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_h2m_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_h2m_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-_r_h2m_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_h2m_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_h2m_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_h2m_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_h2m_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_h2m_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_h2m_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_h2m_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_h2m_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-_r_h2m_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_h2m_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_h2m_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_h2m_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_h2m_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_h2m_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_h2m_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_h2m_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_h2m_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_h2m_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_h2m_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_h2m_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-_r_h2m_ .node rect,#chatgpt-mermaid-_r_h2m_ .node circle,#chatgpt-mermaid-_r_h2m_ .node ellipse,#chatgpt-mermaid-_r_h2m_ .node polygon,#chatgpt-mermaid-_r_h2m_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_h2m_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_h2m_ .mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_h2m_ .edgePaths .flowchart-link{stroke:rgba(255, 255, 255, 0.498);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_h2m_ .marker{fill:rgba(255, 255, 255, 0.498);stroke:rgba(255, 255, 255, 0.498);}#chatgpt-mermaid-_r_h2m_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}predict 接口Depends get_model是否存在依赖替换get_modelget_fake_model真实模型模拟模型否是

### 11.3.3 结合 TestClient 进行测试

```
from fastapi.testclient import TestClient

client = TestClient(app)


def test_predict():

    # 替换依赖
    app.dependency_overrides[get_model] = get_fake_model

    try:
        response = client.post(
            "/predict",
            json=[1, 2, 3]
        )

        assert response.status_code == 200
        assert response.json() == {"result": 6}

    finally:
        # 恢复原有依赖
        app.dependency_overrides.pop(get_model, None)
```

这里没有修改业务代码，就完成了测试环境与正常运行环境之间的依赖切换。

`dependency_overrides` 本质上是一个字典。[FastAPI](https://fastapi.tiangolo.com/advanced/testing-dependencies/?utm_source=chatgpt.com)

```
app.dependency_overrides = {
    原依赖函数: 替代依赖函数
}
```

注意，依赖替换会影响使用该应用实例的其他请求，因此测试结束后应该及时恢复。

---

## 11.4 回顾依赖注入的价值

学习完这两章之后，我们可以重新回答上一章最开始的问题：

**既然普通函数已经可以实现代码复用，为什么 FastAPI 还需要设计 Depends？**

因为 FastAPI 可以接管依赖函数的整个调用过程。

|功能|实现方式|
|---|---|
|自动调用函数|`Depends(func)`|
|自动解析函数参数|FastAPI 参数解析机制|
|自动解析多层依赖|子依赖|
|避免重复计算|`use_cache=True`|
|自动管理资源释放|`yield`|
|控制资源释放时机|`scope`|
|临时替换函数|`dependency_overrides`|

开发者只需要声明接口需要什么，FastAPI 负责解析依赖、调用函数、传递结果以及管理相应的生命周期。

## 11.5 本章总结

核心代码可以浓缩为以下四种形式。

```
# 1. 普通依赖
Depends(get_data)

# 2. 不复用已有缓存
Depends(get_data, use_cache=False)

# 3. 管理资源
def get_resource():
    resource = acquire()
    try:
        yield resource
    finally:
        release(resource)

# 4. 替换依赖
app.dependency_overrides[get_data] = get_fake_data
```

官方参考：

- [子依赖与依赖缓存](https://fastapi.tiangolo.com/tutorial/dependencies/sub-dependencies/?utm_source=chatgpt.com)
- [使用 yield 的依赖](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/?utm_source=chatgpt.com)
- [测试时替换依赖](https://fastapi.tiangolo.com/advanced/testing-dependencies/?utm_source=chatgpt.com)

---

## 后续学习安排

考虑到你的目标是模型部署，跳过原第 12 章的用户认证相关内容，后续章节重新连续编号。

|章节|内容|
|---|---|
|12|路由模块化 `APIRouter`|
|13|同步与异步函数调度|
|14|中间件|
|15|后台任务|
|16|应用生命周期管理|
|17|应用状态与资源共享|
|18|PyTorch 模型部署实战|

下一章学习 **`APIRouter`**，重点理解如何将不同的接口拆分到多个 Python 文件中，以及为什么不应该在每个文件中都创建一个新的 `FastAPI()` 实例来组织同一个应用的路由。