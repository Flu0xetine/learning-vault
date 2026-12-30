使用普通 Python 类，可以这样定义。

```
class User:    def __init__(self, name: str, age: int, email: str):        self.name = name        self.age = age        self.email = email
```

创建对象。

```
user = User(**data)
```

看起来没有问题。但是，如果传入的是下面的数据呢？

```
user = User(    name=123,    age="hello",    email=False)
```

程序依然能够正常执行。因为 Python 的类型注解默认不会在运行时检查数据类型。

```
print(user.name)   # 123print(user.age)    # helloprint(user.email)  # False
```

如果需要尽早保证数据正确，就必须手动编写验证逻辑。

```
class User:    def __init__(self, name: str, age: int, email: str):        if not isinstance(name, str):            raise TypeError("name 必须是字符串")        if type(age) is not int:            raise TypeError("age 必须是整数")        if not isinstance(email, str):            raise TypeError("email 必须是字符串")        self.name = name        self.age = age        self.email = email
```

随着字段数量增加、数据结构变得复杂，还需要处理更多问题。这些工作重复性很高


Pydantic 的基本使用方式可以归纳为以下三步。

```
from pydantic import BaseModel# 1. 定义数据模型class User(BaseModel):    name: str    age: int config# 2. 创建实例，自动完成数据解析与验证user = User(name="Alice", age="18")# 3. 使用数据或将数据序列化print(user.age)print(user.model_dump())print(user.model_dump_json())
```

本章最重要的是理解三个概念。

数据验证，数据解析，序列化

config不会随继承传播