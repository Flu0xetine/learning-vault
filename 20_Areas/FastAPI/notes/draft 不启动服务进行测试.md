# 第 9 章 接口测试基础

## 9.1 需求背景

在前面的学习过程中，我们主要通过两种方式测试接口。

**方式一：通过浏览器访问**

```
http://127.0.0.1:8000/users/1
```

**方式二：通过 Swagger UI 测试**

```
http://127.0.0.1:8000/docs
```

这两种方式都需要启动服务器，然后手动发送请求、查看响应结果。

假设现在有一个包含 100 个接口的项目，每个接口需要测试 5 种情况，那么每次修改代码之后，就可能需要手动测试 500 次。

显然，我们需要一种能够自动执行测试的方式。

FastAPI 提供了 `TestClient`，使我们可以：

- 无需启动 Uvicorn 服务器。
- 直接在 Python 程序中发送模拟请求。
- 获取接口返回的响应。
- 自动判断响应是否符合预期。
- 重复执行测试，检查代码修改是否影响已有功能。

---

## 9.2 TestClient 基本使用

### 9.2.1 定义待测试的接口

继续使用前两章的用户查询接口。

```
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


class User(BaseModel):
    name: str
    age: int


users = {
    1: {"name": "Alice", "age": 18},
    2: {"name": "Bob", "age": 20}
}


@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):

    if user_id not in users:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    return users[user_id]
```

### 9.2.2 创建测试客户端

```
from fastapi.testclient import TestClient

client = TestClient(app)
```

这里将之前创建的 FastAPI 应用实例 `app` 传递给 `TestClient`。

此时，测试客户端就可以直接向这个应用发送请求了。

`TestClient` 由 Starlette 提供，FastAPI 将其重新导出，方便开发者使用。[FastAPI](https://fastapi.tiangolo.com/tutorial/testing/?utm_source=chatgpt.com)

### 9.2.3 发送请求

```
response = client.get("/users/1")
```

### 9.2.4 获取响应结果

```
print(response.status_code)
print(response.json())
```

输出：

```
200
{'name': 'Alice', 'age': 18}
```

完整的测试代码只有几行。

```
from fastapi.testclient import TestClient

client = TestClient(app)

response = client.get("/users/1")

print(response.status_code)
print(response.json())
```

整个过程无需执行：

```
uvicorn main:app --reload
```

---

## 9.3 TestClient 的工作原理

这是本章最值得理解的部分。

为什么没有启动服务器，也能发送 HTTP 请求？

### 9.3.1 正常请求流程

使用浏览器或其他 HTTP 客户端访问接口时，请求需要经过网络和服务器。

#chatgpt-mermaid-_r_g9h_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(255, 255, 255);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_g9h_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_g9h_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_g9h_ .error-icon{fill:rgba(255, 255, 255, 0.03137254901960784);}#chatgpt-mermaid-_r_g9h_ .error-text{fill:rgb(255, 255, 255);stroke:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9h_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_g9h_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_g9h_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_g9h_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_g9h_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_g9h_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_g9h_ .marker{fill:rgba(255, 255, 255, 0.4980392156862745);stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_g9h_ .marker.cross{stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_g9h_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-_r_g9h_ p{margin:0;}#chatgpt-mermaid-_r_g9h_ .label{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9h_ .cluster-label text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9h_ .cluster-label span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9h_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_g9h_ .label text,#chatgpt-mermaid-_r_g9h_ span{fill:rgb(255, 255, 255);color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9h_ .node rect,#chatgpt-mermaid-_r_g9h_ .node circle,#chatgpt-mermaid-_r_g9h_ .node ellipse,#chatgpt-mermaid-_r_g9h_ .node polygon,#chatgpt-mermaid-_r_g9h_ .node path{fill:rgb(26, 40, 61);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-_r_g9h_ .rough-node .label text,#chatgpt-mermaid-_r_g9h_ .node .label text,#chatgpt-mermaid-_r_g9h_ .image-shape .label,#chatgpt-mermaid-_r_g9h_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_g9h_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_g9h_ .rough-node .label,#chatgpt-mermaid-_r_g9h_ .node .label,#chatgpt-mermaid-_r_g9h_ .image-shape .label,#chatgpt-mermaid-_r_g9h_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_g9h_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_g9h_ .root .anchor path{fill:rgba(255, 255, 255, 0.4980392156862745)!important;stroke-width:0;stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_g9h_ .arrowheadPath{fill:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_g9h_ .edgePath .path{stroke:rgba(255, 255, 255, 0.4980392156862745);stroke-width:1px;}#chatgpt-mermaid-_r_g9h_ .flowchart-link{stroke:rgba(255, 255, 255, 0.4980392156862745);fill:none;}#chatgpt-mermaid-_r_g9h_ .edgeLabel{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_g9h_ .edgeLabel p{background-color:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_g9h_ .edgeLabel rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_g9h_ .labelBkg{background-color:rgba(24, 24, 24, 0.5);}#chatgpt-mermaid-_r_g9h_ .cluster rect{fill:rgba(255, 255, 255, 0.03137254901960784);stroke:rgba(255, 255, 255, 0.082);stroke-width:1px;}#chatgpt-mermaid-_r_g9h_ .cluster text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9h_ .cluster span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9h_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:12px;background:rgba(255, 255, 255, 0.03137254901960784);border:1px solid rgba(255, 255, 255, 0.082);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_g9h_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9h_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_g9h_ .icon-shape,#chatgpt-mermaid-_r_g9h_ .image-shape{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_g9h_ .icon-shape p,#chatgpt-mermaid-_r_g9h_ .image-shape p{background-color:rgba(24, 24, 24, 1);padding:2px;}#chatgpt-mermaid-_r_g9h_ .icon-shape .label rect,#chatgpt-mermaid-_r_g9h_ .image-shape .label rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_g9h_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_g9h_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_g9h_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-_r_g9h_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_g9h_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_g9h_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_g9h_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_g9h_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_g9h_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_g9h_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_g9h_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_g9h_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-_r_g9h_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_g9h_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_g9h_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_g9h_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_g9h_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_g9h_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_g9h_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_g9h_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_g9h_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_g9h_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_g9h_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_g9h_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-_r_g9h_ .node rect,#chatgpt-mermaid-_r_g9h_ .node circle,#chatgpt-mermaid-_r_g9h_ .node ellipse,#chatgpt-mermaid-_r_g9h_ .node polygon,#chatgpt-mermaid-_r_g9h_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_g9h_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_g9h_ .mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_g9h_ .edgePaths .flowchart-link{stroke:rgba(255, 255, 255, 0.498);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_g9h_ .marker{fill:rgba(255, 255, 255, 0.498);stroke:rgba(255, 255, 255, 0.498);}#chatgpt-mermaid-_r_g9h_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}浏览器或 HTTP 客户端网络传输UvicornFastAPI 应用路由匹配参数解析与校验执行接口函数生成响应

### 9.3.2 TestClient 请求流程

#chatgpt-mermaid-_r_g9o_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(255, 255, 255);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_g9o_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_g9o_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_g9o_ .error-icon{fill:rgba(255, 255, 255, 0.03137254901960784);}#chatgpt-mermaid-_r_g9o_ .error-text{fill:rgb(255, 255, 255);stroke:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9o_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_g9o_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_g9o_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_g9o_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_g9o_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_g9o_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_g9o_ .marker{fill:rgba(255, 255, 255, 0.4980392156862745);stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_g9o_ .marker.cross{stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_g9o_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-_r_g9o_ p{margin:0;}#chatgpt-mermaid-_r_g9o_ .label{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9o_ .cluster-label text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9o_ .cluster-label span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9o_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_g9o_ .label text,#chatgpt-mermaid-_r_g9o_ span{fill:rgb(255, 255, 255);color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9o_ .node rect,#chatgpt-mermaid-_r_g9o_ .node circle,#chatgpt-mermaid-_r_g9o_ .node ellipse,#chatgpt-mermaid-_r_g9o_ .node polygon,#chatgpt-mermaid-_r_g9o_ .node path{fill:rgb(26, 40, 61);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-_r_g9o_ .rough-node .label text,#chatgpt-mermaid-_r_g9o_ .node .label text,#chatgpt-mermaid-_r_g9o_ .image-shape .label,#chatgpt-mermaid-_r_g9o_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_g9o_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_g9o_ .rough-node .label,#chatgpt-mermaid-_r_g9o_ .node .label,#chatgpt-mermaid-_r_g9o_ .image-shape .label,#chatgpt-mermaid-_r_g9o_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_g9o_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_g9o_ .root .anchor path{fill:rgba(255, 255, 255, 0.4980392156862745)!important;stroke-width:0;stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_g9o_ .arrowheadPath{fill:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_g9o_ .edgePath .path{stroke:rgba(255, 255, 255, 0.4980392156862745);stroke-width:1px;}#chatgpt-mermaid-_r_g9o_ .flowchart-link{stroke:rgba(255, 255, 255, 0.4980392156862745);fill:none;}#chatgpt-mermaid-_r_g9o_ .edgeLabel{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_g9o_ .edgeLabel p{background-color:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_g9o_ .edgeLabel rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_g9o_ .labelBkg{background-color:rgba(24, 24, 24, 0.5);}#chatgpt-mermaid-_r_g9o_ .cluster rect{fill:rgba(255, 255, 255, 0.03137254901960784);stroke:rgba(255, 255, 255, 0.082);stroke-width:1px;}#chatgpt-mermaid-_r_g9o_ .cluster text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9o_ .cluster span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9o_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:12px;background:rgba(255, 255, 255, 0.03137254901960784);border:1px solid rgba(255, 255, 255, 0.082);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_g9o_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_g9o_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_g9o_ .icon-shape,#chatgpt-mermaid-_r_g9o_ .image-shape{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_g9o_ .icon-shape p,#chatgpt-mermaid-_r_g9o_ .image-shape p{background-color:rgba(24, 24, 24, 1);padding:2px;}#chatgpt-mermaid-_r_g9o_ .icon-shape .label rect,#chatgpt-mermaid-_r_g9o_ .image-shape .label rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_g9o_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_g9o_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_g9o_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-_r_g9o_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_g9o_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_g9o_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_g9o_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_g9o_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_g9o_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_g9o_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_g9o_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_g9o_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-_r_g9o_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_g9o_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_g9o_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_g9o_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_g9o_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_g9o_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_g9o_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_g9o_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_g9o_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_g9o_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_g9o_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_g9o_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-_r_g9o_ .node rect,#chatgpt-mermaid-_r_g9o_ .node circle,#chatgpt-mermaid-_r_g9o_ .node ellipse,#chatgpt-mermaid-_r_g9o_ .node polygon,#chatgpt-mermaid-_r_g9o_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_g9o_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_g9o_ .mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_g9o_ .edgePaths .flowchart-link{stroke:rgba(255, 255, 255, 0.498);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_g9o_ .marker{fill:rgba(255, 255, 255, 0.498);stroke:rgba(255, 255, 255, 0.498);}#chatgpt-mermaid-_r_g9o_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}TestClient进程内模拟请求FastAPI 应用路由匹配参数解析与校验执行接口函数生成响应

FastAPI 应用本身实现了 ASGI 接口，因此可以由其他兼容 ASGI 的组件直接调用。

`TestClient` 在进程内部构造请求并调用应用，省去了真实网络传输和 Uvicorn 服务器。

> 外部知识：[ASGI 规范](https://asgi.readthedocs.io/en/latest/specs/main.html) 定义了异步 Web 服务器与 Python Web 应用之间的通信接口。

### 9.3.3 能否直接调用接口函数？

既然都在 Python 程序中运行，为什么不直接这样测试？

```
result = get_user(1)

print(result)
```

当然可以，但两种方式测试的内容不同。

假设接口如下：

```
@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"user_id": user_id}
```

直接调用：

```
result = get_user("abc")

print(result)
```

输出：

```
{'user_id': 'abc'}
```

使用 TestClient：

```
response = client.get("/users/abc")

print(response.status_code)
```

输出：

```
422
```

原因在于，直接调用函数会绕过 FastAPI 的请求处理机制。

|测试内容|直接调用函数|TestClient|
|---|---|---|
|业务逻辑|✅|✅|
|路由匹配|❌|✅|
|请求参数提取|❌|✅|
|参数类型转换|❌|✅|
|参数校验|❌|✅|
|响应模型处理|❌|✅|
|FastAPI 异常处理|❌|✅|
|依赖注入|❌|✅|
|中间件|❌|✅|
|真实网络传输|❌|❌|

**直接调用函数适合测试业务逻辑，TestClient 适合测试完整的应用接口行为。**

---

## 9.4 如何传递不同类型的请求参数

之前的第二至第五章学习了如何在服务端接收参数，现在我们从客户端的角度看看如何传递这些参数。

### 9.4.1 路径参数

服务端：

```
@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"user_id": user_id}
```

客户端：

```
response = client.get("/users/1")
```

### 9.4.2 查询参数

服务端：

```
@app.get("/users")
def get_users(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}
```

客户端：

```
response = client.get(
    "/users",
    params={
        "skip": 10,
        "limit": 20
    }
)
```

对应的请求 URL 为：

```
/users?skip=10&limit=20
```

### 9.4.3 JSON 请求体

服务端：

```
@app.post("/users")
def create_user(user: User):
    return user
```

客户端：

```
response = client.post(
    "/users",
    json={
        "name": "Alice",
        "age": 18
    }
)
```

### 9.4.4 请求头

服务端：

```
from fastapi import Header


@app.get("/token")
def get_token(authorization: str = Header()):
    return {"token": authorization}
```

客户端：

```
response = client.get(
    "/token",
    headers={
        "Authorization": "Bearer test-token"
    }
)
```

### 9.4.5 Cookie

```
client.cookies.set("session_id", "abc123")

response = client.get("/profile")
```

### 9.4.6 表单

```
response = client.post(
    "/login",
    data={
        "username": "Alice",
        "password": "test-password"
    }
)
```

### 9.4.7 文件上传

```
with open("image.jpg", "rb") as f:

    response = client.post(
        "/upload",
        files={
            "file": ("image.jpg", f, "image/jpeg")
        }
    )
```

### 总结

|参数来源|服务端声明|客户端传递|
|---|---|---|
|路径参数|`Path()`|URL|
|查询参数|`Query()`|`params=`|
|JSON 请求体|`Body()`、Pydantic 模型|`json=`|
|请求头|`Header()`|`headers=`|
|Cookie|`Cookie()`|`client.cookies.set()`|
|表单|`Form()`|`data=`|
|文件|`File()`、`UploadFile`|`files=`|

这些客户端操作主要沿用了 HTTPX 风格的请求接口。

> 外部教程：[HTTPX QuickStart](https://www.python-httpx.org/quickstart/)

---

## 9.5 如何获取响应数据

执行：

```
response = client.get("/users/1")
```

得到的是一个响应对象，其中包含完整的 HTTP 响应信息。

|属性或方法|作用|
|---|---|
|`response.status_code`|获取状态码|
|`response.json()`|将 JSON 响应解析为 Python 对象|
|`response.text`|获取文本形式的响应体|
|`response.content`|获取字节形式的响应体|
|`response.headers`|获取响应头|
|`response.cookies`|获取响应 Cookie|
|`response.is_success`|判断状态码是否属于 2xx|

例如：

```
response = client.get("/users/1")

print(response.status_code)
print(response.json())
print(response.text)
print(response.content)
print(response.headers["content-type"])
```

可能输出：

```
200
{'name': 'Alice', 'age': 18}
{"name":"Alice","age":18}
b'{"name":"Alice","age":18}'
application/json
```

注意以下三者的区别：

|表达式|本例返回类型|
|---|---|
|`response.json()`|`dict`|
|`response.text`|`str`|
|`response.content`|`bytes`|

对于后续 PyTorch 模型部署，如果返回预测结果，可以使用 `response.json()`；如果直接返回处理后的图片，则可以使用 `response.content`。

---

## 9.6 自动判断测试结果

目前我们仍然需要通过 `print()` 手动观察结果。

```
response = client.get("/users/1")

print(response.status_code)
print(response.json())
```

可以使用 Python 的 `assert` 自动判断实际结果是否符合预期。

> 外部知识：[Python assert 语句](https://docs.python.org/zh-cn/3/reference/simple_stmts.html#the-assert-statement)

```
response = client.get("/users/1")

assert response.status_code == 200

assert response.json() == {
    "name": "Alice",
    "age": 18
}
```

如果条件成立，程序继续执行；如果条件不成立，则抛出 `AssertionError`。

这样便可以将每一种测试场景封装成独立函数。

### 场景一：正常查询

```
def test_get_user_success():

    response = client.get("/users/1")

    assert response.status_code == 200

    assert response.json() == {
        "name": "Alice",
        "age": 18
    }
```

### 场景二：用户不存在

```
def test_get_user_not_found():

    response = client.get("/users/999")

    assert response.status_code == 404

    assert response.json() == {
        "detail": "用户不存在"
    }
```

### 场景三：参数类型错误

```
def test_get_user_invalid_id():

    response = client.get("/users/abc")

    assert response.status_code == 422

    assert response.json()["detail"][0]["loc"] == [
        "path", "user_id"
    ]
```

这三个测试分别验证了不同的功能。

|测试场景|验证内容|对应章节|
|---|---|---|
|正常查询|响应模型和业务逻辑|第 6 章|
|用户不存在|HTTPException 异常处理|第 7 章|
|参数类型错误|参数解析与校验|第 2 章|

---

## 9.7 使用 pytest 批量执行测试

`TestClient` 负责发送请求和获取响应，`pytest` 可以负责发现测试函数、执行测试和汇总结果。

> 外部教程：[pytest 快速入门](https://docs.pytest.org/en/stable/getting-started.html)

安装：

```
pip install pytest httpx
```

假设项目中有两个文件：

|文件|用途|
|---|---|
|`main.py`|存放 FastAPI 应用|
|`test_main.py`|存放接口测试代码|

### main.py

```
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()


class User(BaseModel):
    name: str
    age: int


users = {
    1: {"name": "Alice", "age": 18},
    2: {"name": "Bob", "age": 20}
}


@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):

    if user_id not in users:
        raise HTTPException(
            status_code=404,
            detail="用户不存在"
        )

    return users[user_id]
```

### test_main.py

```
from fastapi.testclient import TestClient
from main import app

# 创建测试客户端
client = TestClient(app)


# 测试正常响应
def test_get_user_success():

    response = client.get("/users/1")

    assert response.status_code == 200
    assert response.json() == {
        "name": "Alice",
        "age": 18
    }


# 测试业务异常
def test_get_user_not_found():

    response = client.get("/users/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "用户不存在"


# 测试参数校验
def test_get_user_invalid_id():

    response = client.get("/users/abc")

    assert response.status_code == 422
```

在终端执行：

```
pytest -v
```

预期输出类似：

```
test_main.py::test_get_user_success      PASSED
test_main.py::test_get_user_not_found    PASSED
test_main.py::test_get_user_invalid_id   PASSED

3 passed
```

以后每次修改业务代码，只需要重新运行 `pytest`，就可以检查这些接口行为是否仍然符合预期。

---

## 9.8 测试 FastAPI 的自动处理机制

除了测试业务逻辑，我们还可以利用 `TestClient` 验证之前学习的 FastAPI 特性。

### 9.8.1 验证响应模型的字段过滤

回顾第六章的响应模型。

```
class UserOut(BaseModel):
    name: str


@app.get("/profile", response_model=UserOut)
def get_profile():

    return {
        "name": "Alice",
        "password": "test-password",
        "age": 18
    }
```

测试代码：

```
def test_response_model():

    response = client.get("/profile")

    assert response.status_code == 200
    assert response.json() == {"name": "Alice"}

    assert "password" not in response.json()
    assert "age" not in response.json()
```

这样就可以验证 FastAPI 是否正确执行了响应字段过滤。

### 9.8.2 验证自动接口文档

上一章我们学习了 `/openapi.json`，它本身也是一个可以访问的接口。

因此可以直接测试。

```
def test_openapi():

    response = client.get("/openapi.json")

    assert response.status_code == 200

    schema = response.json()

    assert "/users/{user_id}" in schema["paths"]
```

也可以进一步验证异常响应是否已经在文档中声明。

```
def test_openapi_responses():

    schema = client.get("/openapi.json").json()

    responses = schema["paths"]["/users/{user_id}"]["get"]["responses"]

    assert "200" in responses
    assert "422" in responses
    assert "404" in responses
```

注意，针对 9.7 节的 `main.py`，最后一个断言会失败。

因为虽然业务代码中抛出了 `HTTPException(404)`，但没有在路由装饰器中声明 404 响应。

需要修改为：

```
@app.get(
    "/users/{user_id}",
    response_model=User,
    responses={
        404: {"description": "用户不存在"}
    }
)
```

这正好验证了上一章的结论：

**接口的实际运行行为和自动生成的接口文档可以分别进行测试。**

---

## 9.9 TestClient 的两个注意事项

### 9.9.1 未处理的程序异常

假设存在以下接口：

```
@app.get("/error")
def error():
    return 1 / 0
```

使用普通的测试客户端：

```
client = TestClient(app)

response = client.get("/error")
```

默认情况下，`TestClient` 会将服务端未处理的异常重新抛给测试程序。

因此这里会直接出现 `ZeroDivisionError`，以便开发者定位问题。

如果希望测试服务器实际返回的 500 响应，可以设置：

```
client = TestClient(
    app,
    raise_server_exceptions=False
)
```

此时可以执行：

```
response = client.get("/error")

assert response.status_code == 500
```

这里需要和上一章的 `HTTPException` 区分开。

|异常|默认测试表现|
|---|---|
|`HTTPException(404)`|得到 404 响应|
|请求参数校验失败|得到 422 响应|
|未处理的 `ZeroDivisionError`|测试程序抛出异常|

### 9.9.2 应用生命周期

目前我们一直使用：

```
client = TestClient(app)
```

如果后续应用涉及启动时加载模型、关闭时释放资源等生命周期操作，需要使用上下文管理器来触发生命周期。

```
with TestClient(app) as client:

    response = client.get("/users/1")

    assert response.status_code == 200
```

进入 `with` 时执行应用启动逻辑，退出时执行应用关闭逻辑。

这一点在后续学习 `lifespan` 和 PyTorch 模型部署时非常重要。

---

## 9.10 本章总结

本章真正需要掌握的核心代码非常少。

```
from fastapi.testclient import TestClient

client = TestClient(app)


def test_example():

    # 发送请求
    response = client.get("/users/1")

    # 验证状态码
    assert response.status_code == 200

    # 验证响应内容
    assert response.json()["name"] == "Alice"
```

同时，注意区分以下工具的职责。

|工具|职责|
|---|---|
|FastAPI|定义并处理接口|
|TestClient|在进程内模拟接口请求|
|assert|判断结果是否符合预期|
|pytest|自动发现、执行和管理测试|
|Uvicorn|在实际运行时提供网络服务|

官方教程：[FastAPI — Testing](https://fastapi.tiangolo.com/tutorial/testing/?utm_source=chatgpt.com)

---

# 第一阶段学习完成

至此，我们已经完成了接口开发阶段的全部内容。

|功能|核心 API|
|---|---|
|创建应用|`FastAPI()`|
|注册路由|`@app.get()`、`@app.post()`|
|解析请求参数|`Path()`、`Query()`|
|解析请求体|`Body()`|
|提取请求头与 Cookie|`Header()`、`Cookie()`|
|接收表单与文件|`Form()`、`File()`|
|控制响应|`response_model`、`Response`|
|处理异常|`HTTPException`、`exception_handler()`|
|生成文档|`app.openapi()`、`responses`|
|测试接口|`TestClient`|

下一章开始进入第二阶段，也是 FastAPI 最核心的机制之一。

**第 10 章：依赖注入（Dependency Injection）基础。**

我们会从一个很自然的问题开始：

既然已经可以通过定义普通 Python 函数来复用代码，为什么 FastAPI 还需要专门设计一个 `Depends()`？它究竟比直接调用函数多做了什么？