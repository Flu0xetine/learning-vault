from fastapi import FastAPI, Path, Query, Header, Cookie
from typing import Annotated
app = FastAPI()

@app.get("/health")
def health_check():
    return {"status": "ok"}


models = [
    {"id": 1, "name": "ResNet18", "task": "classification"},
    {"id": 2, "name": "YOLOv8", "task": "detection"},
    {"id": 3, "name": "ViT", "task": "classification"},
]

# 1.1
@app.get("/models1/{model_id}")
def get_model1(model_id: Annotated[int, Path(gt=0)]):
    for model in models:
        if model["id"] == model_id:
            return {"model": model}
    return {"message": "Model not found"}

# 1.2如果把获取模型的函数从路由中解耦
def get_model_by_id(model_id: int):
    for model in models:
        if model["id"] == model_id:
            return model
    return None

# 则所有调用这个函数的路由函数必须写 if 判断
@app.get("/models2/{model_id}")
def get_model2(model_id: Annotated[int, Path(gt=0)]):
    model = get_model_by_id(model_id)
    if model:
        return {"model": model} 
    return {"message": "Model not found"}

# 1.3 解耦后使用异常处理
from fastapi import HTTPException


def find_model(model_id: int):
    for model in models:
        if model["id"] == model_id:
            return model

    raise HTTPException(
        status_code=404,
        detail="模型不存在"
    )  # 还可以 return JSONResponse()


@app.get("/models3/{model_id}")
def get_model3(model_id: Annotated[int, Path(gt=0)]):
    model = find_model(model_id)
    return {"model": model}

# 2.自定义异常处理器

