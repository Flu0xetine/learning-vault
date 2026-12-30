
model ↔️字典

dict 只处理一次
modeldump 递归处理模型内部的模型



# 第七章 数据序列化（Serialization）

前六章主要学习了如何将外部数据转换为 Pydantic 模型实例，以及如何在转换过程中执行数据验证。

本章我们学习相反的过程，如何将模型实例转换为其他数据格式。

字典 / JSONPydantic 模型实例字典 / JSON解析与验证序列化

本章主要涉及以下内容。

|小节|内容|
|---|---|
|7.1|什么是序列化|
|7.2|model_dump()|
|7.3|model_dump_json()|
|7.4|Python 模式与 JSON 模式|
|7.5|指定导出的字段|
|7.6|排除未设置值、默认值和 None|
|7.7|嵌套模型的序列化|
|7.8|字段级别的序列化配置|
|7.9|实际应用|

---

# 7.1 什么是序列化？

假设我们定义了一个模型。

```
from pydantic import BaseModel


class User(BaseModel):
    name: str
    age: int


user = User(name="Alice", age=18)
```

此时 `user` 是一个 Python 对象。

```
print(type(user))
```

```
<class '__main__.User'>
```

我们可以在 Python 程序中直接使用它。

```
print(user.name)
print(user.age)
```

但是，如果我们希望：

- 将用户数据保存到 JSON 文件。
- 将用户数据发送给另一个程序。
- 将用户数据写入数据库的 JSON 字段。
- 将用户数据转换为字典，交给其他 Python 函数处理。

就需要将模型实例转换为相应的数据格式。

例如，转换为字典。

```
{
    "name": "Alice",
    "age": 18
}
```

或者转换为 JSON 字符串。

```
{"name":"Alice","age":18}
```

在 Pydantic 中，这些操作统称为序列化。

Pydantic V2 提供了两个主要的序列化方法。

```
user.model_dump()

user.model_dump_json()
```

---

# 7.2 model_dump()

`model_dump()` 用于将模型实例转换为 Python 数据结构。对于普通的 `BaseModel`，其默认返回值是字典。

```
from pydantic import BaseModel


class User(BaseModel):
    name: str
    age: int


user = User(name="Alice", age=18)

data = user.model_dump()
```

```
print(data)
print(type(data))
```

```
{'name': 'Alice', 'age': 18}
<class 'dict'>
```

此时可以使用普通字典的操作方式。

```
print(data["name"])

data["age"] = 20

print(data)
```

```
Alice
{'name': 'Alice', 'age': 20}
```

原模型中的 age 不会因此发生改变。

```
print(user.age)  # 18
```

## 7.2.1 与 dict() 的区别

之前第五章已经简单介绍过这个问题。

对于简单模型，下面两种写法得到的结果可能完全相同。

```
dict(user)

user.model_dump()
```

但对于嵌套模型，区别就体现出来了。

```
class Address(BaseModel):
    city: str


class User(BaseModel):
    name: str
    address: Address


user = User(
    name="Alice",
    address={"city": "Beijing"}
)
```

使用 `dict()`。

```
print(dict(user))
```

```
{
    "name": "Alice",
    "address": Address(city="Beijing")
}
```

使用 `model_dump()`。

```
print(user.model_dump())
```

```
{
    "name": "Alice",
    "address": {
        "city": "Beijing"
    }
}
```

`model_dump()` 会递归处理内部的 Pydantic 模型，并支持后面将要学习的字段筛选、格式转换和自定义序列化规则。

---

# 7.3 model_dump_json()

`model_dump_json()` 用于将模型实例直接转换为 JSON 字符串。

```
class User(BaseModel):
    name: str
    age: int


user = User(name="Alice", age=18)

data = user.model_dump_json()
```

```
print(data)
print(type(data))
```

```
{"name":"Alice","age":18}
<class 'str'>
```

注意，此时得到的是一个字符串。

虽然打印出来的内容与字典非常相似，但不能直接通过字段名称访问。

```
data["name"]  # TypeError
```

因为字符串需要先解析为 Python 数据结构，才能进行类似的操作。

```
import json

result = json.loads(data)

print(result["name"])  # Alice
```

## 7.3.1 格式化 JSON

可以通过 `indent` 参数设置缩进。

```
print(user.model_dump_json(indent=4))
```

```
{
    "name": "Alice",
    "age": 18
}
```

通常：

- 保存供人阅读的 JSON 配置文件时，可以设置缩进。
- 进行数据传输或者写入 JSONL 文件时，通常使用默认的紧凑格式。

## 7.3.2 与 json.dumps() 的关系

对于简单的数据模型，以下两种写法可以产生语义相同的 JSON 数据。

```
import json

# 方法一
data = json.dumps(user.model_dump())

# 方法二
data = user.model_dump_json()
```

但是，当模型包含日期、UUID 等特殊类型时，两种方式就可能产生不同的结果。

这也是我们接下来需要学习 Python 模式与 JSON 模式的原因。

---

# 7.4 Python 模式与 JSON 模式

这是本章第一个重点。

`model_dump()` 实际上具有两种工作模式。

```
model.model_dump(mode="python")

model.model_dump(mode="json")
```

默认使用 Python 模式。

```
model.model_dump()
```

等价于：

```
model.model_dump(mode="python")
```

## 7.4.1 为什么需要两种模式？

因为 Python 支持的数据类型比 JSON 更丰富。

|Python 类型|JSON 是否原生支持|
|---|---|
|`str`|✅|
|`int`|✅|
|有限的 `float`|✅|
|`bool`|✅|
|`None`|✅，对应 null|
|`list`|✅|
|字符串作为键的 `dict`|✅|
|`tuple`|❌|
|`set`|❌|
|`datetime`|❌|
|`UUID`|❌|
|`Decimal`|❌|
|`Path`|❌|

假设我们定义一个训练任务模型。

```
from datetime import datetime
from pathlib import Path
from pydantic import BaseModel


class TrainTask(BaseModel):
    name: str
    created_at: datetime
    image_size: tuple[int, int]
    save_path: Path


task = TrainTask(
    name="ResNet18",
    created_at=datetime(2026, 12, 25, 10, 30),
    image_size=(224, 224),
    save_path=Path("./models/resnet18")
)
```

该模型中包含三个 JSON 不原生支持的数据类型。

下面分别观察三种序列化方式。

## 7.4.2 Python 模式

```
data = task.model_dump(mode="python")

print(data)
```

格式化后的结果如下（以 macOS 或 Linux 为例）。

```
{
    "name": "ResNet18",
    "created_at": datetime.datetime(2026, 12, 25, 10, 30),
    "image_size": (224, 224),
    "save_path": PosixPath("models/resnet18")
}
```

检查字段类型。

```
print(type(data["created_at"]))  # datetime
print(type(data["image_size"]))  # tuple
print(type(data["save_path"]))   # PosixPath
```

可以看到，Python 模式保留了这些 Python 原生对象。

此时如果直接调用：

```
import json

json.dumps(data)
```

就会报错。

```
TypeError: Object of type datetime is not JSON serializable
```

因为 Python 标准库的 JSON 编码器默认不知道如何处理 `datetime`。

## 7.4.3 JSON 模式

```
data = task.model_dump(mode="json")

print(data)
```

结果为：

```
{
    "name": "ResNet18",
    "created_at": "2026-12-25T10:30:00",
    "image_size": [224, 224],
    "save_path": "models/resnet18"
}
```

检查类型。

```
print(type(data))                # dict
print(type(data["created_at"]))  # str
print(type(data["image_size"]))  # list
print(type(data["save_path"]))   # str
```

Pydantic 自动完成了以下转换。

|原始类型|转换后的类型|
|---|---|
|datetime|str|
|tuple|list|
|Path|str|

此时便可以直接使用：

```
json.dumps(data)
```

需要特别注意：

**`model_dump(mode="json")` 返回的依然是 Python 字典，只是其中的数据已经转换为 JSON 兼容的类型。**

## 7.4.4 model_dump_json()

```
data = task.model_dump_json(indent=4)

print(data)
```

```
{
    "name": "ResNet18",
    "created_at": "2026-12-25T10:30:00",
    "image_size": [
        224,
        224
    ],
    "save_path": "models/resnet18"
}
```

```
print(type(data))  # str
```

这时已经完成了 JSON 编码。

## 7.4.5 三种方式的区别



|对比项|`model_dump()`|`model_dump(mode="json")`|`model_dump_json()`|
|---|---|---|---|
|返回类型|dict|dict|str|
|datetime|datetime|str|JSON 字符串中的文本|
|tuple|tuple|list|JSON 数组|
|Path|Path|str|JSON 字符串中的文本|
|可以通过键访问|✅|✅|❌|
|已完成 JSON 编码|❌|❌|✅|
|适用场景|Python 内部处理|交给 JSON 编码器|直接保存或传输|

对于普通模型，可以从功能上这样理解：

```
task.model_dump_json()
```

大致相当于：

```
json.dumps(task.model_dump(mode="json"))
```

两者的具体实现和输出格式可能不同，生成的 JSON 内容通常具有相同语义。

---

# 7.5 指定导出的字段

有时候模型包含很多字段，但实际只需要导出其中一部分。

Pydantic 提供了两个参数。

- `include`：指定需要保留的字段。
- `exclude`：指定需要排除的字段。

准备一个模型。

```
class TrainConfig(BaseModel):
    model_name: str
    epochs: int
    batch_size: int
    learning_rate: float
    save_path: str


config = TrainConfig(
    model_name="ResNet18",
    epochs=20,
    batch_size=32,
    learning_rate=0.001,
    save_path="./models"
)
```

## 7.5.1 include

只导出模型名称和训练轮数。

```
data = config.model_dump(
    include={"model_name", "epochs"}
)

print(data)
```

```
{
    "model_name": "ResNet18",
    "epochs": 20
}
```

注意这里传入的是 Python 集合。

```
{"model_name", "epochs"}
```

而不是列表或字典。

## 7.5.2 exclude

排除保存路径。

```
data = config.model_dump(
    exclude={"save_path"}
)
```

```
{
    "model_name": "ResNet18",
    "epochs": 20,
    "batch_size": 32,
    "learning_rate": 0.001
}
```

## 7.5.3 同时使用 include 和 exclude

```
data = config.model_dump(
    include={"model_name", "epochs", "batch_size"},
    exclude={"epochs"}
)
```

```
{
    "model_name": "ResNet18",
    "batch_size": 32
}
```

可以简单理解为先确定允许导出的字段范围，再排除不需要的字段。

以上参数同样适用于 `model_dump_json()`。

```
config.model_dump_json(
    include={"model_name", "epochs"},
    indent=4
)
```

这些操作只影响当前序列化结果，不会删除原模型中的字段。

---

# 7.6 排除未设置值、默认值和 None

这是本章第二个重点，也是最容易混淆的部分。

Pydantic 提供了三个参数。

```
exclude_unset=True

exclude_defaults=True

exclude_none=True
```

要理解它们的区别，需要回顾第二章中学习的默认值与显式赋值。

## 7.6.1 准备示例

```
class TrainConfig(BaseModel):
    model_name: str
    epochs: int = 10
    batch_size: int = 32
    learning_rate: float = 0.001
    description: str | None = None
    checkpoint: str | None = None
```

创建实例。

```
config = TrainConfig(
    model_name="ResNet18",
    epochs=10,
    learning_rate=0.01,
    description=None
)
```

注意，我们刻意构造了几种不同的情况。

|字段|默认值|实际值|是否显式传入|
|---|---|---|---|
|model_name|无|`"ResNet18"`|✅|
|epochs|10|10|✅|
|batch_size|32|32|❌|
|learning_rate|0.001|0.01|✅|
|description|None|None|✅|
|checkpoint|None|None|❌|

正常导出全部字段。

```
config.model_dump()
```

```
{
    "model_name": "ResNet18",
    "epochs": 10,
    "batch_size": 32,
    "learning_rate": 0.01,
    "description": None,
    "checkpoint": None
}
```

接下来分别使用三个参数。

## 7.6.2 exclude_unset

排除没有被显式设置的字段。

```
config.model_dump(exclude_unset=True)
```

```
{
    "model_name": "ResNet18",
    "epochs": 10,
    "learning_rate": 0.01,
    "description": None
}
```

被排除的字段：

```
batch_size
checkpoint
```

因为创建实例时没有传入这两个字段。

注意，虽然 `epochs=10` 与默认值相同，但依然被保留。

虽然 `description=None`，也依然被保留。

因为它们都是显式传入的。

这与第二章学习的 `model_fields_set` 有直接关系。

```
print(config.model_fields_set)
```

```
{
    "model_name",
    "epochs",
    "learning_rate",
    "description"
}
```

模型创建后主动修改字段，也会将该字段标记为已设置。[pydantic.dev](https://pydantic.dev/docs/validation/latest/concepts/serialization/?utm_source=chatgpt.com)

```
config.batch_size = 64

print(config.model_fields_set)
```

此时集合中会包含 `batch_size`。

下面的示例仍使用修改前的原始配置。

## 7.6.3 exclude_defaults

排除当前值与默认值相等的字段。

```
config.model_dump(exclude_defaults=True)
```

```
{
    "model_name": "ResNet18",
    "learning_rate": 0.01
}
```

被排除的字段：

```
epochs
batch_size
description
checkpoint
```

这里不关心字段是否显式传入，只关心当前值是否与默认值相等。

例如：

```
epochs: int = 10
```

即使创建实例时显式传入：

```
epochs=10
```

由于它仍然等于默认值，所以会被排除。

## 7.6.4 exclude_none

排除当前值为 `None` 的字段。

```
config.model_dump(exclude_none=True)
```

```
{
    "model_name": "ResNet18",
    "epochs": 10,
    "batch_size": 32,
    "learning_rate": 0.01
}
```

被排除的字段：

```
description
checkpoint
```

这里既不关心是否显式传入，也不关心是否等于默认值。

只检查：

```
value is None
```

以下值不会被 `exclude_none` 排除。

```
0
False
""
[]
{}
```

## 7.6.5 三种参数对比

根据前面的示例进行汇总。

✅ 表示保留，❌ 表示排除。

|字段|实际情况|exclude_unset|exclude_defaults|exclude_none|
|---|---|---|---|---|
|model_name|显式传入，无默认值|✅|✅|✅|
|epochs|显式传入，等于默认值|✅|❌|✅|
|batch_size|未传入，使用默认值|❌|❌|✅|
|learning_rate|显式传入，不等于默认值|✅|✅|✅|
|description|显式传入 None|✅|❌|❌|
|checkpoint|未传入，默认 None|❌|❌|❌|

如果使用伪代码来表达三个参数的核心逻辑：

```
# exclude_unset
if field_name not in model.model_fields_set:
    跳过该字段

# exclude_defaults
if 当前值 == 字段默认值:
    跳过该字段

# exclude_none
if 当前值 is None:
    跳过该字段
```

## 7.6.6 三个参数可以组合使用

例如，只希望导出显式设置过且不为 None 的字段。

```
config.model_dump(
    exclude_unset=True,
    exclude_none=True
)
```

```
{
    "model_name": "ResNet18",
    "epochs": 10,
    "learning_rate": 0.01
}
```

多个排除条件同时生效，只要满足其中一个排除条件，该字段就不会被导出。

## 7.6.7 实际应用：部分更新

假设已有一份训练配置。

```
old_config = {
    "epochs": 10,
    "batch_size": 32,
    "checkpoint": "./model.pt"
}
```

现在希望只修改用户明确指定的字段。

定义更新模型。

```
class ConfigUpdate(BaseModel):
    epochs: int | None = None
    batch_size: int | None = None
    checkpoint: str | None = None
```

用户希望将训练轮数修改为 20，并清空 checkpoint。

```
update = ConfigUpdate(
    epochs=20,
    checkpoint=None
)
```

直接导出。

```
update.model_dump()
```

```
{
    "epochs": 20,
    "batch_size": None,
    "checkpoint": None
}
```

如果直接更新，则会意外地将 batch_size 也清空。

使用：

```
changes = update.model_dump(exclude_unset=True)

old_config.update(changes)
```

最终得到：

```
{
    "epochs": 20,
    "batch_size": 32,
    "checkpoint": None
}
```

这里为什么不能使用 `exclude_none=True`？

因为用户明确传入 `checkpoint=None`，表达的是主动清空已有值的意图。

如果排除 None，这个操作就会丢失。

这正是区分未传入字段与显式传入 None 的实际意义。

---

# 7.7 嵌套模型的序列化

前面我们学习了通过集合指定需要导出的字段。

但是，如果模型中包含嵌套模型，该如何控制内部字段的导出？

准备以下模型。

```
class OptimizerConfig(BaseModel):
    name: str
    learning_rate: float
    weight_decay: float


class TrainConfig(BaseModel):
    model_name: str
    epochs: int
    optimizer: OptimizerConfig
```

```
config = TrainConfig(
    model_name="ResNet18",
    epochs=20,
    optimizer={
        "name": "Adam",
        "learning_rate": 0.001,
        "weight_decay": 0.0001
    }
)
```

## 7.7.1 排除整个嵌套字段

```
config.model_dump(
    exclude={"optimizer"}
)
```

```
{
    "model_name": "ResNet18",
    "epochs": 20
}
```

## 7.7.2 排除嵌套模型中的某个字段

例如，只排除优化器中的 `weight_decay`。

```
config.model_dump(
    exclude={
        "optimizer": {"weight_decay"}
    }
)
```

```
{
    "model_name": "ResNet18",
    "epochs": 20,
    "optimizer": {
        "name": "Adam",
        "learning_rate": 0.001
    }
}
```

这里 `exclude` 接收的是嵌套字典。

```
{
    "optimizer": {"weight_decay"}
}
```

外层键指定模型字段，内部集合指定需要排除的子字段。

## 7.7.3 只保留指定的嵌套字段

假设只需要导出模型名称以及学习率。

```
config.model_dump(
    include={
        "model_name": True,
        "optimizer": {"learning_rate"}
    }
)
```

```
{
    "model_name": "ResNet18",
    "optimizer": {
        "learning_rate": 0.001
    }
}
```

其中：

```
"model_name": True
```

表示完整保留这个字段。

```
"optimizer": {"learning_rate"}
```

表示只保留 optimizer 内部的 learning_rate。

## 7.7.4 控制列表内部的字段导出

假设我们有一个实验列表。

```
class Experiment(BaseModel):
    name: str
    accuracy: float
    log_path: str


class Report(BaseModel):
    experiments: list[Experiment]
```

```
report = Report(
    experiments=[
        {
            "name": "A",
            "accuracy": 0.91,
            "log_path": "./logs/a"
        },
        {
            "name": "B",
            "accuracy": 0.95,
            "log_path": "./logs/b"
        }
    ]
)
```

只排除第一个实验的日志路径。

```
report.model_dump(
    exclude={
        "experiments": {
            0: {"log_path"}
        }
    }
)
```

如果希望排除所有实验的日志路径，可以使用特殊键 `__all__`。

```
report.model_dump(
    exclude={
        "experiments": {
            "__all__": {"log_path"}
        }
    }
)
```

得到：

```
{
    "experiments": [
        {
            "name": "A",
            "accuracy": 0.91
        },
        {
            "name": "B",
            "accuracy": 0.95
        }
    ]
}
```

可以将这些规则总结为：

|写法|含义|
|---|---|
|`{"a"}`|字段 a|
|`{"a": True}`|完整字段 a|
|`{"a": {"b"}}`|a 内部的 b|
|`{"a": {0: {"b"}}}`|a 列表第一个元素的 b|
|`{"a": {-1: {"b"}}}`|a 列表最后一个元素的 b|
|`{"a": {"__all__": {"b"}}}`|a 列表所有元素的 b|

---

# 7.8 字段级别的序列化配置

如果某个字段在每次序列化时都需要被排除，那么每次手动编写 `exclude` 就比较麻烦。

可以在定义模型时直接配置。

```
from pydantic import BaseModel, Field


class Experiment(BaseModel):
    name: str
    accuracy: float
    internal_note: str = Field(exclude=True)
```

创建实例。

```
experiment = Experiment(
    name="ResNet18",
    accuracy=0.95,
    internal_note="内部调试记录"
)
```

正常访问字段。

```
print(experiment.internal_note)
```

```
内部调试记录
```

进行序列化。

```
print(experiment.model_dump())
```

```
{
    "name": "ResNet18",
    "accuracy": 0.95
}
```

即使显式使用 `include`，也无法通过这种方式重新包含该字段。

```
experiment.model_dump(
    include={"name", "internal_note"}
)
```

```
{
    "name": "ResNet18"
}
```

字段定义中的 `exclude=True` 具有更高的优先级。

需要注意，它只控制 Pydantic 的序列化输出，不影响字段验证、实例属性访问，也不会自动隐藏对象打印时的字段。

```
internal_note: str = Field(
    exclude=True,
    repr=False
)
```

其中：

|参数|作用|
|---|---|
|`exclude=True`|从 Pydantic 序列化结果中排除|
|`repr=False`|从模型的常规字符串表示中隐藏|

---

# 7.9 实际应用：保存模型配置与 JSONL 数据

## 7.9.1 保存 JSON 配置文件

```
from pathlib import Path
from pydantic import BaseModel


class TrainConfig(BaseModel):
    model_name: str
    epochs: int = 10
    batch_size: int = 32
    learning_rate: float = 0.001


config = TrainConfig(
    model_name="ResNet18",
    epochs=20
)
```

保存完整训练配置。

```
Path("config.json").write_text(
    config.model_dump_json(indent=4),
    encoding="utf-8"
)
```

生成的文件内容为：

```
{
    "model_name": "ResNet18",
    "epochs": 20,
    "batch_size": 32,
    "learning_rate": 0.001
}
```

如果用于保存实验配置以便日后复现，通常建议保留所有实际生效的参数，包括默认值。

否则，一旦后续代码修改了默认值，就可能无法还原原来的训练环境。

## 7.9.2 保存 JSONL 数据集

JSONL 文件要求每一行都是一条独立的 JSON 数据。

```
class Record(BaseModel):
    id: int
    record_text: str
    score: int
```

准备模型实例列表。

```
records = [
    Record(id=1, record_text="Hello", score=1),
    Record(id=2, record_text="ＡＢＣ", score=0),
    Record(id=3, record_text="Python", score=1)
]
```

写入 JSONL 文件。

```
with open("dataset.jsonl", "w", encoding="utf-8") as f:

    for record in records:
        # 每条模型实例序列化为一行 JSON
        f.write(record.model_dump_json() + "\n")
```

生成的文件内容：

```
{"id":1,"record_text":"Hello","score":1}
{"id":2,"record_text":"ＡＢＣ","score":0}
{"id":3,"record_text":"Python","score":1}
```

这里不需要再调用 `json.dumps()`。

如果这样写：

```
json.dumps(record.model_dump_json())
```

就会发生二次 JSON 编码，将原本的 JSON 对象文本再次编码为 JSON 字符串。

例如：

```
"{\"id\":1,\"record_text\":\"Hello\",\"score\":1}"
```

因此，要根据当前数据究竟是字典还是 JSON 字符串，选择对应的处理方式。

---

# 本章总结

## 一、三种主要序列化方式

```
# 导出 Python 字典，保留 Python 特殊类型
obj.model_dump()

# 导出 JSON 兼容的 Python 字典
obj.model_dump(mode="json")

# 导出 JSON 字符串
obj.model_dump_json()
```

## 二、常用参数

```
# 只导出指定字段
obj.model_dump(include={"name", "age"})

# 排除指定字段
obj.model_dump(exclude={"id"})

# 排除未显式设置的字段
obj.model_dump(exclude_unset=True)

# 排除和默认值相等的字段
obj.model_dump(exclude_defaults=True)

# 排除值为 None 的字段
obj.model_dump(exclude_none=True)

# 导出格式化 JSON 字符串
obj.model_dump_json(indent=4)
```

## 三、如何根据需求选择？

|需求|推荐方式|
|---|---|
|转换为字典供 Python 程序使用|`model_dump()`|
|交给其他 JSON 编码器|`model_dump(mode="json")`|
|保存 JSON 文件|`model_dump_json(indent=4)`|
|保存 JSONL 文件|`model_dump_json()`|
|只保存显式设置的字段|`exclude_unset=True`|
|只保存与默认配置不同的参数|`exclude_defaults=True`|
|不希望输出空值 None|`exclude_none=True`|
|指定本次需要导出的字段|`include`|
|指定本次不需要导出的字段|`exclude`|
|始终排除某个字段|`Field(exclude=True)`|

---

下一章学习 **数据解析（Model Validation）**。

其实我们之前一直在使用这种方式创建模型实例。

```
user = User(**data)
```

但是 Pydantic 还提供了以下几个方法。

```
User.model_validate(data)

User.model_validate_json(json_data)

User.model_validate_strings(data)

User.model_construct(**data)
```

下一章重点解决几个问题。

- 既然 `User(**data)` 已经可以创建模型，为什么还需要 `model_validate()`？
- `model_validate_json()` 与先执行 `json.loads()` 再创建模型有什么区别？
- 如何将普通 Python 类的实例转换为 Pydantic 模型？
- `model_construct()` 如何绕过数据验证？什么情况下适合使用它？

# 第八章 数据解析与模型构建

上一章我们学习了如何将 Pydantic 模型实例序列化为字典或 JSON 字符串。

```
user.model_dump()

user.model_dump_json()
```

本章我们学习相反的过程，即如何根据已有的数据构建 Pydantic 模型实例。


实际上，从第一章开始，我们就一直在进行数据解析，只不过使用的是模型的构造方法。

```
user = User(**data)
```

Pydantic V2 还提供了以下几种模型构建方式。

|方法|主要用途|
|---|---|
|`Model(**data)`|通过关键字参数创建模型|
|`Model.model_validate()`|验证 Python 对象并构建模型|
|`Model.model_validate_json()`|直接解析 JSON 并构建模型|
|`Model.model_validate_strings()`|解析由字符串组成的数据结构|
|`Model.model_construct()`|跳过验证直接构建模型|

本章重点理解它们之间的区别，以及各自适合什么场景。

---

# 8.1 构造方法与 model_validate()

## 8.1.1 使用构造方法

首先定义一个训练配置模型。

```
from pydantic import BaseModel, Field


class TrainConfig(BaseModel):
    model_name: str
    epochs: int = Field(gt=0)
    learning_rate: float = Field(gt=0)
```

准备一个字典。

```
data = {
    "model_name": "ResNet18",
    "epochs": "20",
    "learning_rate": "0.001"
}
```

按照之前学习的方式创建模型。

```
config = TrainConfig(**data)
```

这里的 `**` 是 Python 字典解包语法。

等价于：

```
config = TrainConfig(
    model_name="ResNet18",
    epochs="20",
    learning_rate="0.001"
)
```

Pydantic 自动完成数据解析及验证。

```
print(config)
```

```
model_name='ResNet18' epochs=20 learning_rate=0.001
```

## 8.1.2 使用 model_validate()

对于相同的数据，也可以这样创建模型。

```
config = TrainConfig.model_validate(data)
```

```
print(config)
```

```
model_name='ResNet18' epochs=20 learning_rate=0.001
```

注意，这里不需要字典解包。

```
# 构造方法
TrainConfig(**data)

# 类方法
TrainConfig.model_validate(data)
```

对于普通字典输入，在没有额外配置和自定义初始化逻辑的情况下，两者通常得到相同的验证结果。

```
config1 = TrainConfig(**data)
config2 = TrainConfig.model_validate(data)

print(config1 == config2)  # True
```

那么，既然构造方法已经能够完成数据解析，为什么还需要 `model_validate()`？

---

## 8.1.3 两者的区别

### 区别一：接收参数的方式不同

构造方法接收的是关键字参数。

```
TrainConfig(
    model_name="ResNet18",
    epochs=20,
    learning_rate=0.001
)
```

`model_validate()` 接收的是一个待验证的对象。

```
TrainConfig.model_validate(data)
```

因此下面这种写法通常会报错。

```
TrainConfig(data)
```

因为这里将整个字典作为了一个位置参数传入。

### 区别二：可以在调用时配置验证策略

回顾第四章学习的严格模式。

```
config = TrainConfig.model_validate(
    data,
    strict=True
)
```

由于原始数据中的 epochs 和 learning_rate 都是字符串，这次验证会失败。

而普通构造方法无法通过相同的调用参数控制严格模式。

```
TrainConfig(**data, strict=True)
```

这里的 `strict` 会被当作普通输入字段处理，具体行为取决于模型的字段定义和额外字段配置。

`model_validate()` 提供了一系列用于控制本次验证行为的参数。

```
TrainConfig.model_validate(
    data,
    strict=True,
    from_attributes=False,
    context=None
)
```

|参数|作用|
|---|---|
|`strict`|控制本次验证是否采用严格模式|
|`from_attributes`|是否允许从对象属性中读取字段|
|`context`|向验证器传递额外的上下文信息|

### 区别三：能够处理更多类型的输入对象

`model_validate()` 除了可以接收字典，还可以处理：

- 已经创建好的模型实例。
- 普通 Python 类的实例。
- 其他符合模型验证要求的对象。

后面将分别介绍。

### 区别四：输入本身不合法时的异常处理

假设外部数据实际上是一个列表。

```
data = [1, 2, 3]
```

使用构造方法。

```
TrainConfig(**data)
```

会触发 Python 的 `TypeError`，因为列表无法使用 `**` 解包为关键字参数。

使用：

```
TrainConfig.model_validate(data)
```

则通常会触发 Pydantic 的 `ValidationError`。

对于需要统一处理各种外部输入的程序，这一点非常有用。

### 总结

|对比项|`Model(**data)`|`Model.model_validate(data)`|
|---|---|---|
|接收关键字参数|✅|接收完整对象|
|需要字典解包|是|否|
|类型验证|✅|✅|
|字段约束|✅|✅|
|自定义验证器|✅|✅|
|调用时指定严格模式|❌|✅|
|直接读取普通对象属性|❌|✅|
|传递验证上下文|不直接支持|✅|

个人建议：

```
# 在代码中明确构建一个对象
config = TrainConfig(
    model_name="ResNet18",
    epochs=20,
    learning_rate=0.001
)

# 解析从外部获取的数据
config = TrainConfig.model_validate(data)
```

这样可以更清晰地表达代码意图。

---

# 8.2 model_validate_json()

假设现在我们获取到的数据是 JSON 字符串。

```
json_data = """
{
    "model_name": "ResNet18",
    "epochs": 20,
    "learning_rate": 0.001
}
"""
```

注意，此时：

```
print(type(json_data))  # str
```

## 8.2.1 使用 Python 标准库进行解析

按照之前学习的 Python JSON 反序列化知识，可以分两步完成。

```
import json

# 第一步：JSON 字符串转换为 Python 字典
data = json.loads(json_data)

# 第二步：Python 字典转换为 Pydantic 模型
config = TrainConfig.model_validate(data)
```

执行流程如下。

#chatgpt-mermaid-_r_3nk_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(255, 255, 255);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_3nk_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_3nk_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_3nk_ .error-icon{fill:rgba(255, 255, 255, 0.03137254901960784);}#chatgpt-mermaid-_r_3nk_ .error-text{fill:rgb(255, 255, 255);stroke:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3nk_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_3nk_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_3nk_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_3nk_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_3nk_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_3nk_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_3nk_ .marker{fill:rgba(255, 255, 255, 0.4980392156862745);stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_3nk_ .marker.cross{stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_3nk_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-_r_3nk_ p{margin:0;}#chatgpt-mermaid-_r_3nk_ .label{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3nk_ .cluster-label text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3nk_ .cluster-label span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3nk_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_3nk_ .label text,#chatgpt-mermaid-_r_3nk_ span{fill:rgb(255, 255, 255);color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3nk_ .node rect,#chatgpt-mermaid-_r_3nk_ .node circle,#chatgpt-mermaid-_r_3nk_ .node ellipse,#chatgpt-mermaid-_r_3nk_ .node polygon,#chatgpt-mermaid-_r_3nk_ .node path{fill:rgb(26, 40, 61);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-_r_3nk_ .rough-node .label text,#chatgpt-mermaid-_r_3nk_ .node .label text,#chatgpt-mermaid-_r_3nk_ .image-shape .label,#chatgpt-mermaid-_r_3nk_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_3nk_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_3nk_ .rough-node .label,#chatgpt-mermaid-_r_3nk_ .node .label,#chatgpt-mermaid-_r_3nk_ .image-shape .label,#chatgpt-mermaid-_r_3nk_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_3nk_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_3nk_ .root .anchor path{fill:rgba(255, 255, 255, 0.4980392156862745)!important;stroke-width:0;stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_3nk_ .arrowheadPath{fill:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_3nk_ .edgePath .path{stroke:rgba(255, 255, 255, 0.4980392156862745);stroke-width:1px;}#chatgpt-mermaid-_r_3nk_ .flowchart-link{stroke:rgba(255, 255, 255, 0.4980392156862745);fill:none;}#chatgpt-mermaid-_r_3nk_ .edgeLabel{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_3nk_ .edgeLabel p{background-color:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_3nk_ .edgeLabel rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_3nk_ .labelBkg{background-color:rgba(24, 24, 24, 0.5);}#chatgpt-mermaid-_r_3nk_ .cluster rect{fill:rgba(255, 255, 255, 0.03137254901960784);stroke:rgba(255, 255, 255, 0.082);stroke-width:1px;}#chatgpt-mermaid-_r_3nk_ .cluster text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3nk_ .cluster span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3nk_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:12px;background:rgba(255, 255, 255, 0.03137254901960784);border:1px solid rgba(255, 255, 255, 0.082);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_3nk_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3nk_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_3nk_ .icon-shape,#chatgpt-mermaid-_r_3nk_ .image-shape{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_3nk_ .icon-shape p,#chatgpt-mermaid-_r_3nk_ .image-shape p{background-color:rgba(24, 24, 24, 1);padding:2px;}#chatgpt-mermaid-_r_3nk_ .icon-shape .label rect,#chatgpt-mermaid-_r_3nk_ .image-shape .label rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_3nk_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_3nk_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_3nk_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-_r_3nk_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_3nk_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_3nk_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_3nk_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_3nk_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_3nk_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_3nk_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_3nk_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_3nk_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-_r_3nk_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_3nk_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_3nk_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_3nk_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_3nk_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_3nk_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_3nk_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_3nk_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_3nk_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_3nk_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_3nk_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_3nk_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-_r_3nk_ .node rect,#chatgpt-mermaid-_r_3nk_ .node circle,#chatgpt-mermaid-_r_3nk_ .node ellipse,#chatgpt-mermaid-_r_3nk_ .node polygon,#chatgpt-mermaid-_r_3nk_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_3nk_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_3nk_ .mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_3nk_ .edgePaths .flowchart-link{stroke:rgba(255, 255, 255, 0.498);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_3nk_ .marker{fill:rgba(255, 255, 255, 0.498);stroke:rgba(255, 255, 255, 0.498);}#chatgpt-mermaid-_r_3nk_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}JSON 字符串Python 字典TrainConfig 实例json.loadsmodel_validate

## 8.2.2 使用 model_validate_json()

Pydantic 可以直接完成这两个步骤。

```
config = TrainConfig.model_validate_json(json_data)
```

```
print(config)
print(type(config))
```

```
model_name='ResNet18' epochs=20 learning_rate=0.001
<class '__main__.TrainConfig'>
```

它可以接收以下输入类型。

```
str
bytes
bytearray
```

例如：

```
json_bytes = b'{"model_name":"ResNet18","epochs":20,"learning_rate":0.001}'

config = TrainConfig.model_validate_json(json_bytes)
```

因此，当原始数据已经是 JSON 时，通常可以直接使用 `model_validate_json()`。

---

## 8.2.3 两种解析方式完全等价吗？

之前的示例中，两种方式得到了相同结果。

```
TrainConfig.model_validate(json.loads(json_data))

TrainConfig.model_validate_json(json_data)
```

但实际上，它们存在一些重要区别。

### 区别一：执行过程不同

第一种方式首先使用 Python 标准库生成完整的 Python 数据结构，再交给 Pydantic 验证。

第二种方式使用 Pydantic 底层的 JSON 解析能力，将 JSON 解析与模型验证结合起来处理，通常能够减少中间处理开销。

### 区别二：JSON 格式错误时的异常不同

假设 JSON 字符串缺少结尾的大括号。

```
json_data = '{"model_name": "ResNet18"'
```

使用标准库：

```
json.loads(json_data)
```

抛出：

```
json.JSONDecodeError
```

使用 Pydantic：

```
TrainConfig.model_validate_json(json_data)
```

抛出：

```
ValidationError
```

其错误类型为：

```
json_invalid
```

因此可以统一捕获 JSON 格式错误和模型验证错误。

```
from pydantic import ValidationError


try:
    config = TrainConfig.model_validate_json(json_data)

except ValidationError as e:
    print(e.errors())
```

### 区别三：严格模式下的验证规则可能不同

这是最值得注意的一点。

回顾上一章，JSON 本身无法直接表示 Python 中的某些特殊类型，例如：

- datetime
- date
- UUID
- tuple

因此，Pydantic 在直接验证 JSON 时，即使开启严格模式，对于某些类型仍然允许合理的格式转换。[pydantic.dev](https://pydantic.dev/docs/validation/latest/concepts/json/?utm_source=chatgpt.com)

定义一个模型。

```
from datetime import date
from pydantic import BaseModel, ConfigDict


class Event(BaseModel):
    model_config = ConfigDict(strict=True)

    event_date: date
    coordinates: tuple[int, int]
```

准备 JSON 数据。

```
json_data = """
{
    "event_date": "2026-12-25",
    "coordinates": [10, 20]
}
"""
```

直接验证 JSON。

```
event = Event.model_validate_json(json_data)

print(event)
```

验证成功。

```
event_date=datetime.date(2026, 12, 25) coordinates=(10, 20)
```

但是，如果先转换为 Python 字典。

```
import json

data = json.loads(json_data)

event = Event.model_validate(data)
```

则会验证失败。

原因如下。

|字段|模型要求|json.loads 后的类型|Python 严格验证|
|---|---|---|---|
|event_date|date|str|❌|
|coordinates|tuple|list|❌|

直接验证 JSON 时，Pydantic 知道输入来自 JSON，因此允许使用日期字符串表示 date，使用 JSON 数组表示 tuple。

而经过 `json.loads()` 后，Pydantic 接收到的是普通 Python 对象，会按照 Python 对象的严格验证规则处理。

这也是为什么 Pydantic 专门区分 Python 验证模式与 JSON 验证模式。

---

# 8.3 model_validate_strings()

有时候，原始数据已经是一个字典，但是其中的值全部是字符串。

例如：

```
data = {
    "model_name": "ResNet18",
    "epochs": "20",
    "learning_rate": "0.001",
    "use_gpu": "true"
}
```

这种数据经常出现在环境变量、表单数据、CSV 文件等场景中。

定义模型。

```
class TrainConfig(BaseModel):
    model_name: str
    epochs: int
    learning_rate: float
    use_gpu: bool
```

可以使用：

```
config = TrainConfig.model_validate_strings(data)
```

```
print(config)
```

```
model_name='ResNet18' epochs=20 learning_rate=0.001 use_gpu=True
```

检查字段类型。

```
print(type(config.epochs))         # int
print(type(config.learning_rate))  # float
print(type(config.use_gpu))        # bool
```

## 8.3.1 与 model_validate() 有什么区别？

对于上面的例子，使用普通的：

```
TrainConfig.model_validate(data)
```

同样可以得到正确的结果，因为默认宽松模式允许这些类型转换。

两者的区别在于输入数据的定位。

- `model_validate()` 按照 Python 对象的验证规则处理数据。
- `model_validate_strings()` 专门针对由字符串键、字符串值以及嵌套字典组成的数据，采用面向 JSON 的字符串解析规则。

它也支持嵌套结构。

```
class OptimizerConfig(BaseModel):
    learning_rate: float
    weight_decay: float


class TrainConfig(BaseModel):
    epochs: int
    optimizer: OptimizerConfig
```

```
data = {
    "epochs": "20",
    "optimizer": {
        "learning_rate": "0.001",
        "weight_decay": "0.0001"
    }
}
```

```
config = TrainConfig.model_validate_strings(data)

print(config.optimizer.learning_rate)
```

```
0.001
```

需要注意，`model_validate_strings()` 并不会自动将任意字符串当作完整 JSON 文档解析。

例如：

```
data = {
    "epochs": "20",
    "optimizer": '{"learning_rate": 0.001, "weight_decay": 0.0001}'
}
```

这里的 optimizer 仍然是一个字符串。对于要求嵌套模型的字段，通常需要先将其处理为嵌套字典。

这个方法了解即可，日常开发中更常用的还是前面两种验证方法。

---

# 8.4 从普通 Python 对象创建模型

前面我们处理的数据主要是字典和 JSON。

现在考虑另一种情况。

假设已经存在一个普通的 Python 类。

```
class User:
    def __init__(self, name, age):
        self.name = name
        self.age = age
```

创建实例。

```
user = User("Alice", "18")
```

现在希望利用 Pydantic 对这个对象中的属性进行验证和转换。

```
class UserModel(BaseModel):
    name: str
    age: int
```

## 8.4.1 手动提取属性

最直接的方式是：

```
model = UserModel(
    name=user.name,
    age=user.age
)
```

如果存在大量字段，就需要逐个手动提取。

## 8.4.2 使用 from_attributes

Pydantic 可以直接从对象属性中读取数据。

```
model = UserModel.model_validate(
    user,
    from_attributes=True
)
```

```
print(model)
print(type(model.age))
```

```
name='Alice' age=18
<class 'int'>
```

Pydantic 会根据模型定义的字段名称，从原始对象中获取对应的属性。

可以将其简化理解为以下伪代码。

```
data = {}

for field_name in UserModel.model_fields:
    data[field_name] = getattr(user, field_name)

model = UserModel(**data)
```

实际实现还会处理默认值、属性缺失、别名及其他验证规则。

## 8.4.3 在模型中统一配置

如果这个模型经常用于处理普通 Python 对象，可以直接在模型定义中开启。

```
from pydantic import BaseModel, ConfigDict


class UserModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    age: int
```

后续只需要调用：

```
model = UserModel.model_validate(user)
```

即使开启了 `from_attributes=True`，仍然可以正常验证字典。

```
model = UserModel.model_validate({
    "name": "Alice",
    "age": 18
})
```

这一功能在处理数据库 ORM 对象、第三方库返回的对象以及已有业务类时非常有用。

---

# 8.5 验证已经存在的模型实例

考虑下面的代码。

```
class User(BaseModel):
    name: str
    age: int


user1 = User(name="Alice", age=18)

user2 = User.model_validate(user1)
```

这里会不会创建一个新的对象？

```
print(user1 is user2)
```

对于这个简单模型，默认结果为：

```
True
```

Pydantic 发现传入的对象已经是符合要求的模型实例，默认会复用已有实例。

这也意味着一个容易被忽略的问题。

```
user1 = User(name="Alice", age=18)

# 创建实例后直接修改属性
user1.age = "hello"
```

默认情况下，Pydantic 不会在普通属性赋值时重新验证。

```
user2 = User.model_validate(user1)

print(user2.age)
```

结果可能依然为：

```
hello
```

为什么 `model_validate()` 没有发现错误？

因为 Pydantic 默认不会重新验证已有模型实例的字段。

## 8.5.1 revalidate_instances

如果希望每次接收已有模型实例时重新执行字段验证，可以配置：

```
class User(BaseModel):
    model_config = ConfigDict(
        revalidate_instances="always"
    )

    name: str
    age: int
```

```
user = User(name="Alice", age=18)

user.age = "hello"

User.model_validate(user)
```

现在会触发 `ValidationError`。

## 8.5.2 validate_assignment

如果希望在属性被修改的那一刻就进行验证，可以使用：

```
class User(BaseModel):
    model_config = ConfigDict(
        validate_assignment=True
    )

    name: str
    age: int
```

```
user = User(name="Alice", age=18)

user.age = "hello"  # 立即触发 ValidationError
```

这两个配置的作用时机不同。

|配置|验证时机|
|---|---|
|`validate_assignment=True`|修改模型属性时|
|`revalidate_instances="always"`|已有模型实例再次进入验证过程时|

下一章学习模型配置时，我们会进一步展开。

---

# 8.6 model_validate() 的 context 参数

上一章之后，我们已经具备理解验证上下文的基础。

回顾第六章学习的自定义验证器。

```
class TrainConfig(BaseModel):
    epochs: int

    @field_validator("epochs")
    @classmethod
    def check_epochs(cls, value):

        if value > 100:
            raise ValueError("训练轮数不能超过100")

        return value
```

这里将最大训练轮数固定为了 100。

但是，如果我们希望根据运行环境动态设置最大训练轮数：

- 调试环境最多训练 5 轮。
- 测试环境最多训练 20 轮。
- 正式环境最多训练 100 轮。

是否需要定义三个不同的模型？

可以使用验证上下文 `context`。

## 8.6.1 定义验证器

```
from pydantic import (
    BaseModel,
    Field,
    ValidationInfo,
    field_validator
)


class TrainConfig(BaseModel):
    epochs: int = Field(gt=0)

    @field_validator("epochs")
    @classmethod
    def check_epochs(
        cls,
        value: int,
        info: ValidationInfo
    ) -> int:

        # 获取当前验证过程传入的上下文
        context = info.context or {}

        # 没有指定时默认最大为100
        max_epochs = context.get("max_epochs", 100)

        if value > max_epochs:
            raise ValueError(
                f"训练轮数不能超过 {max_epochs}"
            )

        return value
```

这里新增了一个参数。

```
info: ValidationInfo
```

该对象由 Pydantic 自动提供，其中包含当前验证过程的一些额外信息。

## 8.6.2 调用时传递上下文

```
data = {"epochs": 20}
```

调试环境。

```
TrainConfig.model_validate(
    data,
    context={"max_epochs": 5}
)
```

验证失败。

```
训练轮数不能超过 5
```

正式环境。

```
config = TrainConfig.model_validate(
    data,
    context={"max_epochs": 100}
)
```

验证成功。

注意，`context` 并不属于模型的字段。

```
print(config.model_dump())
```

```
{"epochs": 20}
```

上下文仅用于控制验证过程，不会自动保存到模型实例中。

#chatgpt-mermaid-_r_3cr_{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;fill:rgb(255, 255, 255);}@keyframes edge-animation-frame{from{stroke-dashoffset:0;}}@keyframes dash{to{stroke-dashoffset:0;}}#chatgpt-mermaid-_r_3cr_ .edge-animation-slow{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 50s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_3cr_ .edge-animation-fast{stroke-dasharray:9,5!important;stroke-dashoffset:900;animation:dash 20s linear infinite;stroke-linecap:round;}#chatgpt-mermaid-_r_3cr_ .error-icon{fill:rgba(255, 255, 255, 0.03137254901960784);}#chatgpt-mermaid-_r_3cr_ .error-text{fill:rgb(255, 255, 255);stroke:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3cr_ .edge-thickness-normal{stroke-width:1px;}#chatgpt-mermaid-_r_3cr_ .edge-thickness-thick{stroke-width:3.5px;}#chatgpt-mermaid-_r_3cr_ .edge-pattern-solid{stroke-dasharray:0;}#chatgpt-mermaid-_r_3cr_ .edge-thickness-invisible{stroke-width:0;fill:none;}#chatgpt-mermaid-_r_3cr_ .edge-pattern-dashed{stroke-dasharray:3;}#chatgpt-mermaid-_r_3cr_ .edge-pattern-dotted{stroke-dasharray:2;}#chatgpt-mermaid-_r_3cr_ .marker{fill:rgba(255, 255, 255, 0.4980392156862745);stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_3cr_ .marker.cross{stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_3cr_ svg{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:14px;}#chatgpt-mermaid-_r_3cr_ p{margin:0;}#chatgpt-mermaid-_r_3cr_ .label{font-family:-apple-system,"system-ui","Segoe UI",sans-serif;color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3cr_ .cluster-label text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3cr_ .cluster-label span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3cr_ .cluster-label span p{background-color:transparent;}#chatgpt-mermaid-_r_3cr_ .label text,#chatgpt-mermaid-_r_3cr_ span{fill:rgb(255, 255, 255);color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3cr_ .node rect,#chatgpt-mermaid-_r_3cr_ .node circle,#chatgpt-mermaid-_r_3cr_ .node ellipse,#chatgpt-mermaid-_r_3cr_ .node polygon,#chatgpt-mermaid-_r_3cr_ .node path{fill:rgb(26, 40, 61);stroke:rgb(31, 78, 148);stroke-width:1px;}#chatgpt-mermaid-_r_3cr_ .rough-node .label text,#chatgpt-mermaid-_r_3cr_ .node .label text,#chatgpt-mermaid-_r_3cr_ .image-shape .label,#chatgpt-mermaid-_r_3cr_ .icon-shape .label{text-anchor:middle;}#chatgpt-mermaid-_r_3cr_ .node .katex path{fill:#000;stroke:#000;stroke-width:1px;}#chatgpt-mermaid-_r_3cr_ .rough-node .label,#chatgpt-mermaid-_r_3cr_ .node .label,#chatgpt-mermaid-_r_3cr_ .image-shape .label,#chatgpt-mermaid-_r_3cr_ .icon-shape .label{text-align:center;}#chatgpt-mermaid-_r_3cr_ .node.clickable{cursor:pointer;}#chatgpt-mermaid-_r_3cr_ .root .anchor path{fill:rgba(255, 255, 255, 0.4980392156862745)!important;stroke-width:0;stroke:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_3cr_ .arrowheadPath{fill:rgba(255, 255, 255, 0.4980392156862745);}#chatgpt-mermaid-_r_3cr_ .edgePath .path{stroke:rgba(255, 255, 255, 0.4980392156862745);stroke-width:1px;}#chatgpt-mermaid-_r_3cr_ .flowchart-link{stroke:rgba(255, 255, 255, 0.4980392156862745);fill:none;}#chatgpt-mermaid-_r_3cr_ .edgeLabel{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_3cr_ .edgeLabel p{background-color:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_3cr_ .edgeLabel rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_3cr_ .labelBkg{background-color:rgba(24, 24, 24, 0.5);}#chatgpt-mermaid-_r_3cr_ .cluster rect{fill:rgba(255, 255, 255, 0.03137254901960784);stroke:rgba(255, 255, 255, 0.082);stroke-width:1px;}#chatgpt-mermaid-_r_3cr_ .cluster text{fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3cr_ .cluster span{color:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3cr_ div.mermaidTooltip{position:absolute;text-align:center;max-width:200px;padding:2px;font-family:-apple-system,"system-ui","Segoe UI",sans-serif;font-size:12px;background:rgba(255, 255, 255, 0.03137254901960784);border:1px solid rgba(255, 255, 255, 0.082);border-radius:2px;pointer-events:none;z-index:100;}#chatgpt-mermaid-_r_3cr_ .flowchartTitleText{text-anchor:middle;font-size:18px;fill:rgb(255, 255, 255);}#chatgpt-mermaid-_r_3cr_ rect.text{fill:none;stroke-width:0;}#chatgpt-mermaid-_r_3cr_ .icon-shape,#chatgpt-mermaid-_r_3cr_ .image-shape{background-color:rgba(24, 24, 24, 1);text-align:center;}#chatgpt-mermaid-_r_3cr_ .icon-shape p,#chatgpt-mermaid-_r_3cr_ .image-shape p{background-color:rgba(24, 24, 24, 1);padding:2px;}#chatgpt-mermaid-_r_3cr_ .icon-shape .label rect,#chatgpt-mermaid-_r_3cr_ .image-shape .label rect{opacity:0.5;background-color:rgba(24, 24, 24, 1);fill:rgba(24, 24, 24, 1);}#chatgpt-mermaid-_r_3cr_ .label-icon{display:inline-block;height:1em;overflow:visible;vertical-align:-0.125em;}#chatgpt-mermaid-_r_3cr_ .node .label-icon path{fill:currentColor;stroke:revert;stroke-width:revert;}#chatgpt-mermaid-_r_3cr_ .node .neo-node{stroke:rgb(31, 78, 148);}#chatgpt-mermaid-_r_3cr_ [data-look="neo"].node rect,#chatgpt-mermaid-_r_3cr_ [data-look="neo"].cluster rect,#chatgpt-mermaid-_r_3cr_ [data-look="neo"].node polygon{stroke:url(#chatgpt-mermaid-_r_3cr_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_3cr_ [data-look="neo"].swimlane.cluster rect{filter:none;}#chatgpt-mermaid-_r_3cr_ [data-look="neo"].node path{stroke:url(#chatgpt-mermaid-_r_3cr_-gradient);stroke-width:1px;}#chatgpt-mermaid-_r_3cr_ [data-look="neo"].node .outer-path{filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_3cr_ [data-look="neo"].node .neo-line path{stroke:rgb(31, 78, 148);filter:none;}#chatgpt-mermaid-_r_3cr_ [data-look="neo"].node circle{stroke:url(#chatgpt-mermaid-_r_3cr_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_3cr_ [data-look="neo"].node circle .state-start{fill:#000000;}#chatgpt-mermaid-_r_3cr_ [data-look="neo"].icon-shape .icon{fill:url(#chatgpt-mermaid-_r_3cr_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_3cr_ [data-look="neo"].icon-shape .icon-neo path{stroke:url(#chatgpt-mermaid-_r_3cr_-gradient);filter:drop-shadow( 1px 2px 2px rgba(185,185,185,1));}#chatgpt-mermaid-_r_3cr_ .node text{font-size:14px;font-weight:600;letter-spacing:normal;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_3cr_ .edgeLabels text{font-size:13px;font-weight:600;letter-spacing:-0.08px;fill:rgb(153, 206, 255);}#chatgpt-mermaid-_r_3cr_ .node tspan[font-weight="normal"],#chatgpt-mermaid-_r_3cr_ .edgeLabels tspan[font-weight="normal"]{font-weight:600;}#chatgpt-mermaid-_r_3cr_ .edgeLabel .label rect{opacity:1;rx:13px;ry:13px;fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-width:1px;}#chatgpt-mermaid-_r_3cr_ .node rect,#chatgpt-mermaid-_r_3cr_ .node circle,#chatgpt-mermaid-_r_3cr_ .node ellipse,#chatgpt-mermaid-_r_3cr_ .node polygon,#chatgpt-mermaid-_r_3cr_ .node path{fill:rgb(0, 40, 77);stroke:rgba(255, 255, 255, 0.1);stroke-width:1px;}#chatgpt-mermaid-_r_3cr_ .node rect{rx:16px;ry:16px;}#chatgpt-mermaid-_r_3cr_ .mermaid-decision .label-container{fill:rgb(0, 14, 26);stroke:rgb(26, 62, 95);stroke-dasharray:2,2;}#chatgpt-mermaid-_r_3cr_ .edgePaths .flowchart-link{stroke:rgba(255, 255, 255, 0.498);stroke-width:1px;stroke-linecap:round;stroke-linejoin:round;}#chatgpt-mermaid-_r_3cr_ .marker{fill:rgba(255, 255, 255, 0.498);stroke:rgba(255, 255, 255, 0.498);}#chatgpt-mermaid-_r_3cr_ :root{--mermaid-font-family:-apple-system,"system-ui","Segoe UI",sans-serif;}输入数据epochs=20model_validate上下文max_epochs=100内置类型与约束验证自定义验证器读取 info.context比较 epochs 和 max_epochs保存模型字段 epochs=20

这也是 `model_validate()` 相较于普通构造方法的重要能力之一。

---

# 8.7 model_construct()

前面的所有方法都涉及数据验证。

但 Pydantic 还提供了一个特殊的方法，可以跳过验证，直接构建模型实例。

```
Model.model_construct()
```

## 8.7.1 基本用法

```
from pydantic import BaseModel, Field


class User(BaseModel):
    name: str
    age: int = Field(ge=0)
```

使用正常的构造方法。

```
user = User(
    name="Alice",
    age=-10
)
```

验证失败。

使用 `model_construct()`。

```
user = User.model_construct(
    name="Alice",
    age=-10
)
```

```
print(user)
```

```
name='Alice' age=-10
```

成功创建了模型实例。

甚至可以传入错误的类型。

```
user = User.model_construct(
    name=123,
    age="hello"
)
```

```
print(user.name)       # 123
print(user.age)        # hello
print(type(user.age))  # str
```

由于跳过了验证，Pydantic 不会执行：

- 常规字段类型检查。
- 自动类型转换。
- 字段约束验证。
- 自定义验证器。
- 必填字段完整性验证。

## 8.7.2 是否还会使用默认值？

会。

```
class User(BaseModel):
    name: str
    age: int = 18
```

```
user = User.model_construct(name="Alice")

print(user)
```

```
name='Alice' age=18
```

默认值和默认值工厂仍然能够生效。

因此，跳过验证并不意味着跳过所有模型构建逻辑。

## 8.7.3 是否还会自动构建嵌套模型？

不会。

这是使用 `model_construct()` 时非常重要的一个注意事项。

```
class Address(BaseModel):
    city: str


class User(BaseModel):
    name: str
    address: Address
```

准备数据。

```
data = {
    "name": "Alice",
    "address": {
        "city": "Beijing"
    }
}
```

分别使用两种方法。

```
user1 = User.model_validate(data)

user2 = User.model_construct(**data)
```

查看内部字段类型。

```
print(type(user1.address))  # Address
print(type(user2.address))  # dict
```

对于 user1：

```
print(user1.address.city)  # Beijing
```

对于 user2：

```
print(user2.address.city)
```

会触发：

```
AttributeError: 'dict' object has no attribute 'city'
```

如果希望通过 `model_construct()` 正确构建嵌套模型，需要自行构建内部模型实例。

```
address = Address.model_construct(
    city="Beijing"
)

user = User.model_construct(
    name="Alice",
    address=address
)
```

## 8.7.4 什么情况下需要跳过验证？

主要有以下几种情况。

- 数据已经经过可靠验证，且已经具备正确的 Python 类型。
- 自定义验证器包含不希望重复执行的操作。
- 自定义验证器具有非幂等的数据转换逻辑。

例如，第六章曾经写过这样的验证器。

```
class Example(BaseModel):
    number: int

    @field_validator("number")
    @classmethod
    def double_number(cls, value: int) -> int:
        return value * 2
```

创建实例。

```
obj1 = Example(number=10)

print(obj1.number)  # 20
```

导出后重新验证。

```
data = obj1.model_dump()

obj2 = Example.model_validate(data)

print(obj2.number)  # 40
```

由于验证器再次执行，数据又被乘以 2。

如果已经确认导出的数据可以直接用于重建这个模型，则可以使用：

```
obj3 = Example.model_construct(**data)

print(obj3.number)  # 20
```

不过，不应仅仅为了提高性能就默认使用 `model_construct()`。Pydantic V2 的验证过程已经经过优化，对于简单模型，正常验证甚至可能更快，应根据实际测试决定。[pydantic.dev](https://pydantic.dev/docs/validation/latest/concepts/models/?utm_source=chatgpt.com)

---

# 8.8 综合应用：解析 JSONL 数据集

结合上一章学习的序列化，我们现在可以完成一个完整的数据读取、验证和写入流程。

假设 JSONL 文件包含以下数据。

```
{"id":1,"record_text":"Hello","score":1}
{"id":"2","record_text":"Python","score":1}
{"id":3,"record_text":123,"score":0}
{"id":4,"record_text":"ＡＢＣ","score":0}
{"id":5,"record_text":"Test","score":2}
```

定义模型。

```
from pydantic import BaseModel, ConfigDict, Field, ValidationError


class Record(BaseModel):
    # 禁止自动类型转换
    model_config = ConfigDict(strict=True)

    id: int
    record_text: str = Field(max_length=10000)
    score: int = Field(ge=0, le=1)
```

逐行读取、验证并保存。

```
with (
    open("input.jsonl", "r", encoding="utf-8") as fin,
    open("output.jsonl", "w", encoding="utf-8") as fout
):
    for line_no, line in enumerate(fin, start=1):

        try:
            # JSON 字符串直接解析为 Record 实例
            record = Record.model_validate_json(line)

        except ValidationError as e:

            # 同时处理 JSON 语法错误和字段验证错误
            for error in e.errors():
                location = error["loc"]
                reason = error["msg"]

                print(
                    f"[过滤] 第 {line_no} 行，"
                    f"位置 {location}，原因 {reason}"
                )

            continue

        # 将验证成功的模型实例重新序列化为 JSON
        fout.write(record.model_dump_json() + "\n")

        print(f"[通过] 第 {line_no} 行")
```

最终输出：

```
{"id":1,"record_text":"Hello","score":1}
{"id":4,"record_text":"ＡＢＣ","score":0}
```

整个过程的核心只有两行。

```
# 解析与验证
record = Record.model_validate_json(line)

# 序列化
line = record.model_dump_json()
```

这个示例只负责逐条数据的结构和字段验证。如果还要求 ID 全局唯一，则需要另外维护跨记录的状态。

---

# 8.9 Pydantic 与 Python 序列化、反序列化的关系

结合你之前学习的 Python 序列化与反序列化，可以将这些方法放在一起理解。

假设我们有一个模型实例。

```
user = User(name="Alice", age=18)
```

对于 Python 标准库的 `json` 模块：

```
# Python 基础数据结构 → JSON 字符串
json.dumps(data)

# JSON 字符串 → Python 基础数据结构
json.loads(text)
```

对于 Pydantic：

```
# 模型实例 → JSON 字符串
user.model_dump_json()

# JSON 字符串 → 模型实例
User.model_validate_json(text)
```

两者的一个重要区别在于，Pydantic 在解析过程中还知道目标模型的数据结构、字段类型和验证规则。

|操作|Python JSON|Pydantic|
|---|---|---|
|序列化|`json.dumps(data)`|`obj.model_dump_json()`|
|反序列化及解析|`json.loads(text)`|`Model.model_validate_json(text)`|
|解析结果|字典、列表等基础类型|指定的模型实例|
|自动字段验证|❌|✅|
|自动创建嵌套模型|❌|✅|
|执行自定义验证规则|❌|✅|

Pydantic 的解析还可能改变原始数据，例如类型转换、填充默认值和执行自定义验证器。因此，序列化后再次解析，并不总能保证对象状态完全相同。

---

# 本章总结

## 一、五种模型构建方式

```
# 1. 手动创建模型
user = User(name="Alice", age=18)

# 2. 验证 Python 数据
user = User.model_validate(data)

# 3. 验证 JSON 字符串
user = User.model_validate_json(json_data)

# 4. 验证由字符串组成的字典
user = User.model_validate_strings(string_data)

# 5. 跳过验证直接构建模型
user = User.model_construct(**data)
```

## 二、方法对比

|方法|输入|执行常规验证|自动构建嵌套模型|
|---|---|---|---|
|`Model(**data)`|关键字参数|✅|✅|
|`model_validate()`|Python 对象|✅|✅|
|`model_validate_json()`|JSON 文本或字节|✅|✅|
|`model_validate_strings()`|字符串组成的字典|✅|✅|
|`model_construct()`|关键字参数|❌|❌|

## 三、第七章与第八章的对应关系

这是目前为止最值得记住的一组 API。

|数据转换方向|方法|
|---|---|
|字典 → 模型|`Model.model_validate(data)`|
|模型 → 字典|`obj.model_dump()`|
|JSON → 模型|`Model.model_validate_json(text)`|
|模型 → JSON|`obj.model_dump_json()`|

---

下一章学习 **模型配置（ConfigDict）**。

实际上，我们已经在前面的章节中多次使用过它。

```
class User(BaseModel):
    model_config = ConfigDict(
        strict=True,
        extra="forbid",
        frozen=True,
        validate_assignment=True,
        validate_default=True,
        from_attributes=True,
        revalidate_instances="always",
    )
```

下一章会系统地介绍这些配置项，尤其是以下几个问题。

- 如果传入模型没有定义的字段，Pydantic 如何处理？
- `extra="ignore"`、`"allow"`、`"forbid"` 有什么区别？
- 如何禁止模型创建后修改属性？
- `frozen=True` 能否阻止列表内部元素被修改？
- 如何为整个项目中的模型设置统一的验证规则？