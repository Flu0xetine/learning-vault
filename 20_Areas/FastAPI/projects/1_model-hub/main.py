from fastapi import FastAPI, Path, Query, Header, Cookie
from typing import Annotated

app = FastAPI(
    title="Model Hub API",
    description="API for managing and serving machine learning models.",
    version="1.0.0",
)

# 准备数据

models = [
    {"id": 1, "name": "ResNet18", "task": "classification"},
    {"id": 2, "name": "YOLOv8", "task": "detection"},
    {"id": 3, "name": "ViT", "task": "classification"},
]

# 0.注册路由  方法:get - 路径:/hello - 调用函数:hello()
@app.get("/hello")
def hello():
    return {"message": "hello world"}

# 1.使用路径接收参数，参数会传给函数接收的同名变量
# 类型注解：int 有几个作用：自动把 URL 中的 model_id 转成整数、参数不是整数时返回 422 验证错误、Swagger /docs 会显示参数类型、编辑器能提供类型检查和代码提示

# @app.get("/models/{model_id}")
# def get_model(model_id: int):
#     return {"model": models[model_id - 1]}

# 2.使用 Path() 来声明参数的验证规则
@app.get("/models/{model_id}")
def get_model(model_id: Annotated[int, Path(gt=0)]):
    for model in models:
        if model["id"] == model_id:
            return {"model": model}
    return {"message": "Model not found"}

# 3. Path() 和 Query() 都可以用来声明参数的验证规则，指定数据来源，Path() 用于路径参数，Query() 用于查询参数

# @app.get("/models")
# def get_models(
#             limit: Annotated[int, Query(ge=1, le=100)] = 10):
#     return {"models": models[:limit]} # 返回前 limit 个模型

# 补充可选参数 task

@app.get("/models")
def get_models(
                limit: Annotated[int, Query(ge=1, le=100)] = 10,
                task: Annotated[str | None, Query()] = None):
    if task is not None:
        models_filtered = [model for model in models if model["task"] == task]
    else:
        models_filtered = models
    return {"models": models_filtered[:limit]}

# 4.1 构建数据模型接收请求体数据
from pydantic import BaseModel

class ModelCreate(BaseModel):
    name: str
    task: str

# 4.2 数据模型接收body内的数据
@app.post("/models")
def create_model(model: ModelCreate):

    new_id = max(
    (model["id"] for model in models),
    default=0
) + 1
    
    new_model = {
    **model.model_dump(),
    "id": new_id
}
    models.append(new_model)
    return {"model": new_model}

# 5. 混用Path、Body :修改模型

@app.put("/models/{model_id}")
def update_model(
    model_id: Annotated[int, Path(gt=0)],
    new_model: ModelCreate
):  
    for model in models:
        if model["id"] == model_id:
            model.update(new_model.model_dump())
            return {"model": model}
    return {"message": "Model not found"}

# 6.请求头和 cookie 获取

@app.get("/client-info")
def get_client_info(
    user_agent: Annotated[str | None, Header()]=  None, # 默认对应User-Agent
    version: Annotated[str | None, Header(alias="X-Client-Version")] = None, # 手动指定
    session_id: Annotated[str | None, Cookie()] = None
):
    return {
        "user_agent": user_agent,
        "version": version,
        "session_id": session_id
    }

# 7.文件上传
from fastapi import UploadFile

@app.post("/images")
async def upload_image(image: UploadFile):
    return {
        "filename": image.filename,
        "content_type": image.content_type,
        "size": image.size
    }

# 8.表单加文件
# 文件与普通字段可以通过 multipart/form-data 一起提交
# 而JSON 数据不能，但可以序列化为字符串，作为表单字段提交
from fastapi import Form

@app.post("/images_form")
async def upload_image_form(image: UploadFile,
                            description: Annotated[str, Form()],):
    return {
        "filename": image.filename,
        "description": description
    }

# 9.响应模型

# 定义
class ModelResponse(BaseModel):
    id: int
    name: str
    task: str

# 使用响应模型，写在路由装饰器中，FastAPI 会自动把返回值转换为响应模型定义的格式。

@app.get("/example", response_model=ModelResponse)
def example():
    return {
        "id": 1,
        "name": "ResNet18",
        "task": "classification",
        "file_path": "/server/models/resnet18.pth",
        "internal_note": "内部测试模型"
    } # 返回的字典中包含了响应模型中没有的字段，FastAPI 会自动过滤掉这些字段，只返回响应模型中定义的字段，如果少了返回 500

# 使用响应模型改写获取前 limit 个模型的接口，返回的模型列表中每个模型都符合响应模型的定义。
class ModelsResponse(BaseModel):
    models: list[ModelResponse]

@app.get("/models_rsmd", response_model=ModelsResponse)
def get_models(
                limit: Annotated[int, Query(ge=1, le=100)] = 10,
                task: Annotated[str | None, Query()] = None):
    if task is not None:
        models_filtered = [model for model in models if model["task"] == task]
    else:
        models_filtered = models
    return {"models": models_filtered[:limit]}

# 10.修改 Response 对象的状态码和响应内容
from fastapi import status,Response

# 在路由函数中接收 Response 对象，函数内修改状态码和响应内容

@app.get("/models_changed_response/{model_id}") 
def get_model(model_id: Annotated[int, Path(gt=0)],
            response: Response):
    response.headers["X-API-Version"] = "1.0.0"

    for model in models:
        if model["id"] == model_id:
            return {"model": model}
        
    response.status_code = status.HTTP_404_NOT_FOUND
    return {"message": "Model not found"}

# 这里成功和失败的返回结构不同
# 如果还想要使用响应模型，可以使用联合类型实现
# @app.get("/models/{model_id}",response_model=Success | Error)

# @app.post("/models", status_code=201)可以静态设定状态码