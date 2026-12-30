
原
```
from fastapi import FastAPI

app = FastAPI()

# 模型管理
@app.get("/models/list")
def list_models():
    ...


@app.get("/models/info")
def model_info():
    ...


# 模型推理
@app.post("/predict/image")
def predict_image():
    ...


@app.post("/predict/text")
def predict_text():
    ...
```

模块化
1.main中导入并注册
2.其他文件中创建路由对象并声明函数
```
# main.py

from fastapi import FastAPI

import models
import predict

app = FastAPI()

# 注册模型管理路由
app.include_router(models.router) # 可添加prefix

# 注册模型推理路由
app.include_router(predict.router)

```

```
# models.py

from fastapi import APIRouter

router = APIRouter() # 代替 app = FastAPI() ，可添加 prefix


@router.get("/models/list") # router 代替 app
def list_models():
    return ["ResNet", "CLIP"]


@router.get("/models/info")
def model_info():
    return {
        "name": "ResNet18",
        "version": "1.0"
    }
```