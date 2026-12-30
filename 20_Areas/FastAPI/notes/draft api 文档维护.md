
# 第 8 章 自动接口文档

## 8.1 需求背景

假设我们已经开发完成了一个后端服务，现在需要让其他开发人员调用我们的接口。

对方需要知道：

- 有哪些接口可以调用？
- 每个接口的请求路径和请求方法是什么？
- 需要传入哪些参数？
- 参数有哪些类型和取值限制？
- 返回的数据结构是什么？
- 可能出现哪些异常？

通常，我们需要额外编写一份接口文档，并在接口发生变化时同步更新。

但是回顾前七章，我们发现这些信息大部分已经在代码中声明过了。

```
from typing import Annotated

from fastapi import FastAPI, Path, HTTPException
from pydantic import BaseModel

app = FastAPI()


class User(BaseModel):
    name: str
    age: int


@app.get("/users/{user_id}", response_model=User)
def get_user(
    user_id: Annotated[int, Path(gt=0)]
):
    if user_id != 1:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    return {"name": "Alice", "age": 18}
```

通过这段代码，FastAPI 已经能够获取以下信息。

|接口信息|信息来源|
|---|---|
|请求方法|`app.get()`|
|请求路径|`/users/{user_id}`|
|参数名称|`user_id`|
|参数位置|`Path()`|
|参数类型|`int`|
|参数限制|`gt=0`|
|正常响应结构|`response_model=User`|
|正常响应字段|`User` 模型|

既然这些信息已经存在于代码中，能否直接利用它们生成接口文档？

这就是 FastAPI 自动接口文档机制所解决的问题。

---

## 8.2 自动接口文档的工作原理

首先需要区分三个概念。

|名称|作用|默认访问路径|
|---|---|---|
|OpenAPI|描述 API 的标准规范|`/openapi.json`|
|Swagger UI|将接口描述展示为交互式文档|`/docs`|
|ReDoc|将接口描述展示为阅读型文档|`/redoc`|

> 外部知识：[OpenAPI 规范](https://spec.openapis.org/oas/latest.html) 是一种用于描述 HTTP API 的标准，本章只关注 FastAPI 如何使用它。

三者之间的关系如下。

#chatgpt-mermaid-_r_d10_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(255, 255, 255);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_d10_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_d10_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_d10_ .error-icon{fill:rgba(255, 255, 255, 0.03137254901960784);}#chatgpt-mermaid-_r_d10_ .error-text{fill:rgb(255, 255, 255);stroke:rgb(255, 255, 255);}#chatgpt-mermaid-_r_d10_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_d10_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_d10_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_d10_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_d10_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_d10_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_d10_ .marker{fill:rgba(255, 255, 255, 0.4980392156862745);stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_d10_ .marker.cross{stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_d10_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-_r_d10_ p{margin:0;}#chatgpt-mermaid-_r_d10_ .label{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_d10_ .cluster-label text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_d10_ .cluster-label span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_d10_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_d10_ .label text,#chatgpt-mermaid-_r_d10_ span{fill:rgb(255, 255, 255);color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_d10_ .node rect,#chatgpt-mermaid-_r_d10_ .node circle,#chatgpt-mermaid-_r_d10_ .node ellipse,#chatgpt-mermaid-_r_d10_ .node polygon,#chatgpt-mermaid-_r_d10_ .node path{fill:rgb(26, 40, 61);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-_r_d10_ .rough-node .label text,#chatgpt-mermaid-_r_d10_ .node .label text,#chatgpt-mermaid-_r_d10_ .image-shape .label,#chatgpt-mermaid-_r_d10_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_d10_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_d10_ .rough-node .label,#chatgpt-mermaid-_r_d10_ .node .label,#chatgpt-mermaid-_r_d10_ .image-shape .label,#chatgpt-mermaid-_r_d10_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_d10_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_d10_ .root .anchor path{fill:rgba(255, 255, 255, 0.4980392156862745)!important;stroke-width:0;stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_d10_ .arrowheadPath{fill:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_d10_ .edgePath .path{stroke:rgba(255, 255, 255, 0.4980392156862745);stroke-width:1px;}#chatgpt-mermaid-_r_d10_ .flowchart-link{stroke:rgba(255, 255, 255, 0.4980392156862745);fill:none;}#chatgpt-mermaid-_r_d10_ .edgeLabel{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_d10_ .edgeLabel p{background-color:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_d10_ .edgeLabel rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_d10_ .labelBkg{background-color:rgba(24, 24, 24, 0.5);}#chatgpt-mermaid-_r_d10_ .cluster rect{fill:rgba(255, 255, 255, 0.03137254901960784);stroke:rgba(255, 255, 255, 0.082);stroke-width:1px;}#chatgpt-mermaid-_r_d10_ .cluster text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_d10_ .cluster span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_d10_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:12px;background:rgba(255, 255, 255, 0.03137254901960784);border:1px solid rgba(255, 255, 255, 0.082);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_d10_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_d10_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_d10_ .icon-shape,#chatgpt-mermaid-_r_d10_ .image-shape{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_d10_ .icon-shape p,#chatgpt-mermaid-_r_d10_ .image-shape p{background-color:rgba(24, 24, 24, 1);padding:2px;}#chatgpt-mermaid-_r_d10_ .icon-shape .label rect,#chatgpt-mermaid-_r_d10_ .image-shape .label rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_d10_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_d10_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_d10_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-_r_d10_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_d10_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_d10_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_d10_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_d10_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_d10_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_d10_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_d10_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_d10_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-_r_d10_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_d10_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_d10_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_d10_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_d10_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_d10_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_d10_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_d10_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_d10_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_d10_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_d10_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_d10_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-_r_d10_ .node rect,#chatgpt-mermaid-_r_d10_ .node circle,#chatgpt-mermaid-_r_d10_ .node ellipse,#chatgpt-mermaid-_r_d10_ .node polygon,#chatgpt-mermaid-_r_d10_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_d10_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_d10_ .mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_d10_ .edgePaths .flowchart-link{stroke:rgba(255, 255, 255, 0.498);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_d10_ .marker{fill:rgba(255, 255, 255, 0.498);stroke:rgba(255, 255, 255, 0.498);}#chatgpt-mermaid-_r_d10_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}路由注册信息FastAPI参数声明与校验规则请求模型与响应模型OpenAPI SchemaSwagger UIReDoc其他支持 OpenAPI 的工具

FastAPI 负责生成符合 OpenAPI 规范的接口描述数据，Swagger UI 和 ReDoc 负责将这些数据渲染成可阅读的网页。

因此，同一份接口描述可以拥有不同的展示形式。

### 8.2.1 OpenAPI Schema

启动服务后访问：

[http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json)

可以看到一个 JSON 对象。

以上面的接口为例，简化后的部分内容如下：

```
{
    "info": {
        "title": "FastAPI",
        "version": "0.1.0"
    },
    "paths": {
        "/users/{user_id}": {
            "get": {
                "summary": "Get User",
                "parameters": [
                    {
                        "name": "user_id",
                        "in": "path",
                        "required": true,
                        "schema": {
                            "type": "integer",
                            "exclusiveMinimum": 0
                        }
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Successful Response"
                    },
                    "422": {
                        "description": "Validation Error"
                    }
                }
            }
        }
    }
}
```

可以发现，之前在 Python 代码中声明的信息已经被转换成了标准化的 JSON 数据。

我们也可以直接在 Python 中获取这些数据。

```
schema = app.openapi()

print(schema)
```

`app.openapi()` 返回一个 Python 字典，默认会在首次生成后缓存结果。

### 8.2.2 Swagger UI

访问：

[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

可以在页面中：

- 查看所有接口。
- 查看参数类型和限制。
- 查看请求体与响应体结构。
- 输入请求参数。
- 点击 `Try it out` 和 `Execute` 发起真实请求。
- 查看实际响应结果。

### 8.2.3 ReDoc

访问：

[http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

ReDoc 更偏向于接口文档的阅读和查阅。

这两个页面默认都使用 FastAPI 生成的 OpenAPI Schema。[FastAPI](https://fastapi.tiangolo.com/tutorial/metadata/?utm_source=chatgpt.com)

---

## 8.3 自定义应用级文档

自动生成的文档已经包含了接口的基本信息，但 FastAPI 无法自动知道项目名称、业务用途等信息。

我们可以在创建 FastAPI 实例时进行补充。

```
from fastapi import FastAPI

app = FastAPI(
    title="用户管理系统",
    description="提供用户查询、创建和删除功能。",
    version="1.0.0"
)
```

常用参数如下。

|参数|作用|
|---|---|
|`title`|API 名称|
|`summary`|API 简介|
|`description`|API 详细描述，支持 Markdown|
|`version`|当前 API 的版本|
|`contact`|联系方式|
|`license_info`|许可证信息|
|`docs_url`|Swagger UI 访问路径|
|`redoc_url`|ReDoc 访问路径|
|`openapi_url`|OpenAPI Schema 访问路径|

这里的 `version` 是我们开发的 API 的版本，与 FastAPI 框架自身的版本无关。

### 修改文档访问路径

```
app = FastAPI(
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)
```

### 关闭文档页面

```
app = FastAPI(
    docs_url=None,
    redoc_url=None
)
```

此时仍然可以访问 `/openapi.json`。

如果希望同时关闭默认的 OpenAPI Schema 接口以及依赖它的两个文档页面：

```
app = FastAPI(
    openapi_url=None
)
```

关闭文档不会关闭业务接口，也不能替代接口认证和权限控制。[FastAPI](https://fastapi.tiangolo.com/tutorial/metadata/?utm_source=chatgpt.com)

---

## 8.4 自定义接口级文档

应用级信息通过 `FastAPI()` 配置，而具体接口的信息可以通过路由装饰器配置。

```
@app.get(
    "/users/{user_id}",
    response_model=User,
    tags=["用户管理"],
    summary="查询用户",
    description="根据用户 ID 查询用户的基本信息。",
    response_description="查询成功，返回用户信息"
)
def get_user(user_id: int):
    return {"name": "Alice", "age": 18}
```

### 8.4.1 常用参数

|参数|作用|
|---|---|
|`tags`|接口分组|
|`summary`|接口标题|
|`description`|接口详细描述|
|`response_description`|正常响应说明|
|`responses`|补充响应信息|
|`deprecated`|标记接口已弃用|
|`include_in_schema`|是否将接口加入文档|

这些配置大部分用于补充接口文档信息，不会改变接口的业务逻辑。

### 8.4.2 使用 tags 进行接口分组

当接口数量较多时，可以对接口进行分类。

```
@app.get("/users", tags=["用户管理"])
def get_users():
    ...


@app.post("/users", tags=["用户管理"])
def create_user():
    ...


@app.get("/models", tags=["模型管理"])
def get_models():
    ...


@app.post("/predict", tags=["模型推理"])
def predict():
    ...
```

Swagger UI 中将按照标签对接口进行分组。

|分组|接口|
|---|---|
|用户管理|`GET /users`|
|用户管理|`POST /users`|
|模型管理|`GET /models`|
|模型推理|`POST /predict`|

需要注意，`tags` 只负责文档中的分类，不会改变请求路径和代码的组织结构。

后续学习的 `APIRouter` 才涉及路由的模块化组织。

### 8.4.3 使用函数文档字符串

FastAPI 可以直接读取函数的文档字符串（docstring），作为接口的详细描述。

```
@app.get(
    "/users/{user_id}",
    summary="查询用户",
    tags=["用户管理"]
)
def get_user(user_id: int):
    """
    根据用户 ID 查询用户信息。

    返回以下内容：

    - 用户姓名
    - 用户年龄
    """

    return {"name": "Alice", "age": 18}
```

当没有显式设置 `description` 时，FastAPI 会使用函数的文档字符串，并支持 Markdown 格式。[FastAPI](https://fastapi.tiangolo.com/tutorial/path-operation-configuration/?utm_source=chatgpt.com)

### 8.4.4 标记接口已弃用

```
@app.get("/old-users", deprecated=True)
def old_get_users():
    ...
```

此时文档会将该接口标记为已弃用，但接口仍然可以正常调用。

### 8.4.5 隐藏接口

```
@app.get("/internal", include_in_schema=False)
def internal():
    return {"message": "internal"}
```

该接口不会出现在自动生成的 OpenAPI 文档中，但仍然能够通过对应的 URL 访问。

---

## 8.5 自定义参数文档

之前在学习 `Query()`、`Path()` 和 `Body()` 时，我们主要关注它们的参数来源声明和校验功能。

实际上，它们还可以用于补充参数的文档信息。

```
from typing import Annotated

from fastapi import Path, Query


@app.get("/users/{user_id}")
def get_user(
    user_id: Annotated[
        int,
        Path(
            gt=0,
            title="用户 ID",
            description="需要查询的用户唯一标识",
            examples=[1, 2, 3]
        )
    ],

    detail: Annotated[
        bool,
        Query(
            description="是否返回详细信息",
            examples=[True]
        )
    ] = False
):
    return {
        "user_id": user_id,
        "detail": detail
    }
```

这里可以将参数分成两类。

|参数|用途|是否影响运行时校验|
|---|---|---|
|`gt=0`|限制数值大于 0|是|
|`title`|参数标题|否|
|`description`|参数说明|否|
|`examples`|示例数据|否|
|`= False`|参数默认值|影响缺省行为|

这体现了 FastAPI 的一个重要设计特点。

**一份参数声明可以同时用于请求解析、数据校验和接口文档生成。**

不需要为这三个功能分别维护一套参数定义。

---

## 8.6 自定义异常响应文档

这是本章最值得注意的部分，也与上一章直接相关。

回顾下面的代码：

```
@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):

    if user_id != 1:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    return {"name": "Alice", "age": 18}
```

实际上，这个接口可能返回三种响应。

|状态码|场景|默认是否出现在文档中|
|---|---|---|
|200|查询成功|是|
|404|用户不存在|否|
|422|请求参数校验失败|是|

### 为什么 FastAPI 不知道存在 404？

因为 FastAPI 生成文档时主要读取的是：

- 路由装饰器中的配置信息。
- 函数签名。
- 参数类型注解。
- 请求与响应模型。
- 依赖项声明。

它不会通过分析函数体中的所有业务分支来推断可能发生的异常。

```
if user_id != 1:
    raise HTTPException(status_code=404)
```

这部分属于运行时业务逻辑。

因此，我们需要主动声明额外的响应信息。

### 8.6.1 使用 responses

```
@app.get(
    "/users/{user_id}",
    response_model=User,
    responses={
        404: {"description": "用户不存在"},
        403: {"description": "没有访问权限"}
    }
)
def get_user(user_id: int):

    if user_id != 1:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    return {"name": "Alice", "age": 18}
```

`responses` 接收一个字典，键为 HTTP 状态码，值为对应的响应描述。

此时 Swagger UI 会额外展示 403 和 404 两种响应，即使当前代码中尚未实现 403 的业务逻辑。

### 8.6.2 声明异常响应模型

如果还希望文档展示异常响应的数据结构，可以定义一个模型。

```
class ErrorResponse(BaseModel):
    detail: str
```

然后在 `responses` 中使用它。

```
@app.get(
    "/users/{user_id}",
    response_model=User,
    responses={
        404: {
            "model": ErrorResponse,
            "description": "用户不存在"
        }
    }
)
def get_user(user_id: int):

    if user_id != 1:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    return {"name": "Alice", "age": 18}
```

FastAPI 会将这里的模型转换为对应的 OpenAPI Schema。[FastAPI](https://fastapi.tiangolo.com/advanced/additional-responses/?utm_source=chatgpt.com)

### 8.6.3 response_model 与 responses 的区别

这两个参数非常容易混淆。

|对比项|`response_model`|`responses`|
|---|---|---|
|主要用途|声明主要响应模型|补充不同状态码的响应说明|
|生成接口文档|是|是|
|自动校验普通返回值|是|否|
|自动过滤普通返回值字段|是|否|
|自动产生异常响应|否|否|
|可以描述多个状态码|否|是|

尤其需要记住：

```
responses={
    404: {"model": ErrorResponse}
}
```

这段代码只是在文档中声明 404 响应的数据结构。

即使实际返回的错误数据与 `ErrorResponse` 不一致，FastAPI 也不会因为这个声明而自动进行响应校验。

同样，上一章中我们如果通过 `exception_handler` 修改了默认的 422 响应格式，也需要相应调整文档声明，否则实际响应与文档可能不一致。

---

## 8.7 FastAPI 在什么时候生成接口文档？

结合前面学习的路由注册和参数解析机制，可以将整个过程分为三个阶段。

### 第一阶段：路由注册

在加载 Python 模块、执行路由装饰器时，FastAPI 分析函数签名并记录相关信息。

```
@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):
    ...
```

### 第二阶段：生成接口描述

当首次调用 `app.openapi()`，例如访问 `/openapi.json` 时，FastAPI 根据已注册的路由信息生成 OpenAPI Schema，并默认缓存结果。

### 第三阶段：处理业务请求

当客户端访问 `/users/1` 时，FastAPI 根据之前的声明进行请求解析、校验、函数调用和响应处理。

#chatgpt-mermaid-_r_cs1_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(255, 255, 255);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_cs1_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_cs1_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_cs1_ .error-icon{fill:rgba(255, 255, 255, 0.03137254901960784);}#chatgpt-mermaid-_r_cs1_ .error-text{fill:rgb(255, 255, 255);stroke:rgb(255, 255, 255);}#chatgpt-mermaid-_r_cs1_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_cs1_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_cs1_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_cs1_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_cs1_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_cs1_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_cs1_ .marker{fill:rgba(255, 255, 255, 0.4980392156862745);stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_cs1_ .marker.cross{stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_cs1_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-_r_cs1_ p{margin:0;}#chatgpt-mermaid-_r_cs1_ .label{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_cs1_ .cluster-label text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_cs1_ .cluster-label span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_cs1_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_cs1_ .label text,#chatgpt-mermaid-_r_cs1_ span{fill:rgb(255, 255, 255);color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_cs1_ .node rect,#chatgpt-mermaid-_r_cs1_ .node circle,#chatgpt-mermaid-_r_cs1_ .node ellipse,#chatgpt-mermaid-_r_cs1_ .node polygon,#chatgpt-mermaid-_r_cs1_ .node path{fill:rgb(26, 40, 61);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-_r_cs1_ .rough-node .label text,#chatgpt-mermaid-_r_cs1_ .node .label text,#chatgpt-mermaid-_r_cs1_ .image-shape .label,#chatgpt-mermaid-_r_cs1_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_cs1_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_cs1_ .rough-node .label,#chatgpt-mermaid-_r_cs1_ .node .label,#chatgpt-mermaid-_r_cs1_ .image-shape .label,#chatgpt-mermaid-_r_cs1_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_cs1_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_cs1_ .root .anchor path{fill:rgba(255, 255, 255, 0.4980392156862745)!important;stroke-width:0;stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_cs1_ .arrowheadPath{fill:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_cs1_ .edgePath .path{stroke:rgba(255, 255, 255, 0.4980392156862745);stroke-width:1px;}#chatgpt-mermaid-_r_cs1_ .flowchart-link{stroke:rgba(255, 255, 255, 0.4980392156862745);fill:none;}#chatgpt-mermaid-_r_cs1_ .edgeLabel{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_cs1_ .edgeLabel p{background-color:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_cs1_ .edgeLabel rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_cs1_ .labelBkg{background-color:rgba(24, 24, 24, 0.5);}#chatgpt-mermaid-_r_cs1_ .cluster rect{fill:rgba(255, 255, 255, 0.03137254901960784);stroke:rgba(255, 255, 255, 0.082);stroke-width:1px;}#chatgpt-mermaid-_r_cs1_ .cluster text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_cs1_ .cluster span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_cs1_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:12px;background:rgba(255, 255, 255, 0.03137254901960784);border:1px solid rgba(255, 255, 255, 0.082);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_cs1_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_cs1_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_cs1_ .icon-shape,#chatgpt-mermaid-_r_cs1_ .image-shape{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_cs1_ .icon-shape p,#chatgpt-mermaid-_r_cs1_ .image-shape p{background-color:rgba(24, 24, 24, 1);padding:2px;}#chatgpt-mermaid-_r_cs1_ .icon-shape .label rect,#chatgpt-mermaid-_r_cs1_ .image-shape .label rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_cs1_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_cs1_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_cs1_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-_r_cs1_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_cs1_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_cs1_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_cs1_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_cs1_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_cs1_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_cs1_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_cs1_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_cs1_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-_r_cs1_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_cs1_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_cs1_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_cs1_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_cs1_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_cs1_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_cs1_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_cs1_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_cs1_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_cs1_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_cs1_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_cs1_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-_r_cs1_ .node rect,#chatgpt-mermaid-_r_cs1_ .node circle,#chatgpt-mermaid-_r_cs1_ .node ellipse,#chatgpt-mermaid-_r_cs1_ .node polygon,#chatgpt-mermaid-_r_cs1_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_cs1_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_cs1_ .mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_cs1_ .edgePaths .flowchart-link{stroke:rgba(255, 255, 255, 0.498);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_cs1_ .marker{fill:rgba(255, 255, 255, 0.498);stroke:rgba(255, 255, 255, 0.498);}#chatgpt-mermaid-_r_cs1_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}执行路由装饰器分析函数签名及路由配置保存路由信息请求接口文档请求业务接口生成或读取 OpenAPI SchemaSwagger UI 展示文档参数解析与校验执行接口函数处理响应

可以看到，文档生成和业务请求处理共享了部分声明信息，但属于两个独立的执行过程。

**生成接口文档时，不需要执行接口函数中的业务代码。**

---

## 8.8 本章总结

自动接口文档相关的 FastAPI 知识可以分为四个层次。

|层次|配置位置|常用参数|
|---|---|---|
|应用级|`FastAPI()`|`title`、`description`、`version`|
|接口级|`@app.get()` 等|`summary`、`tags`、`deprecated`|
|参数级|`Query()`、`Path()` 等|`description`、`examples`|
|响应级|路由装饰器|`response_model`、`responses`|

本章最重要的是理解 FastAPI 的声明式设计。

```
@app.get(
    "/users/{user_id}",
    response_model=User,
    responses={404: {"model": ErrorResponse}}
)
def get_user(
    user_id: Annotated[int, Path(gt=0)]
):
    ...
```

同一份声明可以服务于多个功能：

- 路由注册。
- 参数来源识别。
- 请求数据校验。
- 响应数据校验与序列化。
- 自动接口文档生成。

同时需要分清哪些声明会影响运行行为，哪些声明仅用于文档展示。

### 官方参考

- [Metadata and Docs URLs](https://fastapi.tiangolo.com/tutorial/metadata/?utm_source=chatgpt.com)
- [Path Operation Configuration](https://fastapi.tiangolo.com/tutorial/path-operation-configuration/?utm_source=chatgpt.com)
- [Additional Responses in OpenAPI](https://fastapi.tiangolo.com/advanced/additional-responses/?utm_source=chatgpt.com)

---

**下一章：第 9 章 接口测试基础**

我们将学习 FastAPI 的 `TestClient`，重点理解为什么不需要启动 Uvicorn 服务器，也能够通过 Python 代码模拟 HTTP 请求，并验证前面八章中学习的参数解析、响应模型和异常处理机制。