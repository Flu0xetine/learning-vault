**从功能实现上来说，GET 和 POST 完全可以满足绝大多数业务需求。** 甚至只使用 POST，也可以实现增删改查。

使用 PUT、PATCH、DELETE 等方法，主要是为了统一接口语义，并利用 HTTP 协议对不同方法定义的行为特性。

## 1. 只使用 GET 和 POST 可以吗？

假设我们需要实现一个模型管理系统。

```
@app.get("/get_model/{model_id}")
def get_model(model_id: int):
    ...

@app.post("/create_model")
def create_model():
    ...

@app.post("/update_model/{model_id}")
def update_model(model_id: int):
    ...

@app.post("/delete_model/{model_id}")
def delete_model(model_id: int):
    ...
```

这样完全可以正常工作。

客户端通过 URL 中的动词判断这个接口的用途。

## 2. 为什么还要设计 PUT 等方法？

按照 REST 风格的接口设计，我们通常使用 URL 表示资源，使用 HTTP 方法表示对资源执行的操作。

```
@app.get("/models/{model_id}")
def get_model(model_id: int):
    ...

@app.post("/models")
def create_model():
    ...

@app.put("/models/{model_id}")
def replace_model(model_id: int):
    ...

@app.patch("/models/{model_id}")
def update_model(model_id: int):
    ...

@app.delete("/models/{model_id}")
def delete_model(model_id: int):
    ...
```

两种设计对比如下。

|操作|仅使用 GET 和 POST|REST 风格|
|---|---|---|
|查询模型|GET `/get_model/1`|GET `/models/1`|
|创建模型|POST `/create_model`|POST `/models`|
|整体替换模型|POST `/replace_model/1`|PUT `/models/1`|
|部分修改模型|POST `/update_model/1`|PATCH `/models/1`|
|删除模型|POST `/delete_model/1`|DELETE `/models/1`|

这样即使没有阅读接口文档，也能大致判断接口的用途。

## 3. PUT 和 POST 更重要的区别——幂等性

这是 HTTP 区分这些方法的重要原因。

**幂等性（Idempotency）指对同一请求执行一次和执行多次，对服务器产生的预期效果相同。**

### POST 创建资源

```
POST /models
```

```
{
    "name": "ResNet18",
    "epochs": 10
}
```

连续发送三次，服务器可能创建三条记录。

|ID|name|epochs|
|---|---|---|
|1|ResNet18|10|
|2|ResNet18|10|
|3|ResNet18|10|

POST 不保证幂等性。

### PUT 替换资源

```
PUT /models/1
```

```
{
    "name": "ResNet18",
    "epochs": 10
}
```

连续发送三次，最终资源状态仍然相同。

|ID|name|epochs|
|---|---|---|
|1|ResNet18|10|

PUT 具有幂等语义，也可以用于在指定地址创建资源。

### 幂等性有什么实际意义？

假设客户端发送请求后发生网络超时，客户端无法判断服务器是否已经执行成功。

- POST 创建请求直接重试，可能导致重复创建。
- PUT 替换请求可以按照幂等语义安全重试。

这对分布式系统尤其重要。

## 4. PUT 和 PATCH 有什么区别？

假设服务器原有数据为：

```
{
    "name": "ResNet18",
    "epochs": 10,
    "batch_size": 32
}
```

现在只想修改训练轮数。

**PUT 通常提交完整的资源表示。**

```
PUT /models/1
```

```
{
    "name": "ResNet18",
    "epochs": 20,
    "batch_size": 32
}
```

**PATCH 可以只提交需要修改的内容。**

```
PATCH /models/1
```

```
{
    "epochs": 20
}
```

## 5. FastAPI 会强制执行这些规则吗？

**不会。**

例如下面的代码在 FastAPI 中完全合法。

```
@app.put("/models")
def create_model():
    # 每次调用都新增一条记录
    ...
```

即使你的实现违反了 PUT 的幂等语义，FastAPI 也不会自动阻止你。

FastAPI 负责根据 HTTP 方法和路径匹配处理函数，具体业务行为由开发者实现。

## 6. 总结

|HTTP 方法|常见用途|幂等性|安全性（只读语义）|
|---|---|---|---|
|GET|查询|是|是|
|POST|创建、提交任务|不保证|否|
|PUT|整体替换或指定地址创建|是|否|
|PATCH|局部修改|不保证|否|
|DELETE|删除|是|否|

对于你后续的 PyTorch 模型部署，如果只需要以下两个接口：

```
@app.get("/models")
def list_models():
    ...

@app.post("/predict")
def predict():
    ...
```

那么 GET 和 POST 就已经足够了，没有必要刻意使用其他 HTTP 方法。

**HTTP 方法的选择属于 Web API 设计知识，FastAPI 提供了对应的路由注册方式。**