## 目录

- [[#1. 核心概念]]
- [[#2. Field 可选参数与常见写法]]
- [[#3. 使用 Annotated]]
  - [[#3.1 约束嵌套类型（主要作用）]]
  - [[#3.2 复用类型约束]]

## 1. 核心概念

`Field()` 用来给 Pydantic 字段附加额外信息，例如默认值、验证约束、别名和 JSON Schema 描述。它返回 `FieldInfo` 对象。

```python
from pydantic import BaseModel, Field

class User(BaseModel):
    age: int = Field(ge=0, le=150)
```

## 2. Field 可选参数与常见写法

`Field()` 可接收默认值、验证约束、别名和文档元数据等参数。下表汇总常见选项；具体参数是否适用，取决于字段类型和模型类型。

> [!note]- Field可选参数
>| 参数                      | 作用                                                              | 类型                                  |
> | ----------------------- | --------------------------------------------------------------- | ----------------------------------- |
> | `default`               | 设置字段的默认值，当创建模型时未传入该字段，则使用此值                                     | `Any`                               |
> | `default_factory`       | 指定一个可调用对象，每次创建模型且未传入该字段时，调用它生成默认值                               | `...`                               |
> | `validate_default`      | 是否对默认值执行类型转换、字段约束检查和自定义验证，默认不验证                                 | `bool \| None`                      |
> | `gt`                    | 限制字段值必须大于指定值，不包含边界值                                             | `SupportsGt \| None`                |
> | `le`                    | 限制字段值必须小于或等于指定值，包含边界值                                           | `SupportsLe \| None`                |
> | `multiple_of`           | 限制字段值必须是指定数值的整数倍                                                | `float \| None`                     |
> | `allow_inf_nan`         | 是否允许浮点数或 Decimal 类型出现正无穷、负无穷和 NaN                               | `bool \| None`                      |
> | `max_digits`            | 限制 Decimal 类型允许的最大数字总位数，包括整数部分和小数部分                             | `int \| None`                       |
> | `decimal_places`        | 限制 Decimal 类型允许的最大小数位数                                          | `int \| None`                       |
> | `min_length`            | 限制字符串的最小字符数量，或列表、字典等容器的最少元素数量                                   | `int \| None`                       |
> | `pattern`               | 使用正则表达式限制字符串的内容或格式，验证时检查是否存在匹配                                  | `str \| Pattern[str] \| None`       |
> | `strict`                | 是否对该字段启用严格模式，限制验证过程中自动进行的类型转换                                   | `bool \| None`                      |
> | `coerce_numbers_to_str` | 是否允许将整数、浮点数等数值自动转换为字符串，严格模式下无效                                  | `bool \| None`                      |
> | `union_mode`            | 控制联合类型的验证策略，`smart` 选择最合适的匹配类型，`left_to_right` 按声明顺序选择首个验证成功的类型 | `Literal['smart', 'left_to_right']` |
> | `discriminator`         | 指定用于区分联合类型中不同模型的判别字段或判别逻辑，使 Pydantic 能够直接选择对应的模型进行验证            | `str \| Discriminator \| None`      |
> | `fail_fast`             | 验证列表、元组、集合等容器时，是否在遇到第一个元素验证错误后立即停止                              | `bool \| None`                      |
> | `alias`                 | 同时设置数据输入和序列化输出时使用的字段别名，不改变模型内部的属性名称                             | `str \| None`                       |
> | `validation_alias`      | 单独指定验证时从外部数据读取字段所使用的名称，支持多个候选名称和嵌套路径，优先于 `alias`                | `...`                               |
> | `serialization_alias`   | 单独指定序列化时使用的字段名称，启用别名输出时优先于 `alias`                              | `str \| None`                       |
> | `alias_priority`        | 控制手动设置的别名与自动别名生成器之间的优先级，决定手动别名是否可以被覆盖                           | `int \| None`                       |
> | `exclude`               | 是否在序列化时排除该字段，被排除的字段仍然可以参与验证和属性访问                                | `bool \| None`                      |
> | `exclude_if`            | 指定一个接收字段值并返回布尔值的函数，当返回 `True` 时，在序列化结果中排除该字段                    | `Callable[[Any], bool] \| None`     |
> | `repr`                  | 控制打印模型实例或调用 `repr()` 时是否显示该字段，不影响序列化结果                          | `bool`                              |
> | `frozen`                | 是否禁止模型创建后对该字段重新赋值，但不会阻止对列表等可变对象内部内容的修改                          | `bool \| None`                      |
> | `title`                 | 设置字段在生成的 JSON Schema 中显示的标题，方便阅读和生成文档                           | `str \| None`                       |
> | `field_title_generator` | 指定一个函数，根据字段名称和字段配置信息动态生成字段标题                                    | `...`                               |
> | `description`           | 设置字段的详细说明，用于描述字段的含义、用途及相关要求，不直接参与数据验证                           | `str \| None`                       |
> | `examples`              | 提供一组字段的示例数据，用于 JSON Schema 和文档展示，不作为默认值或验证规则                    | `list[Any] \| None`                 |
> | `deprecated`            | 将字段标记为已弃用，可以指定弃用提示信息，访问该字段时可触发弃用警告                              | `Deprecated \| str \| bool \| None` |
> | `json_schema_extra`     | 向字段生成的 JSON Schema 中添加额外属性，或通过函数修改生成的 Schema                    | `...`                               |
> | `init`                  | 控制字段是否作为 Dataclass 初始化方法 `__init__()` 的参数                       | `bool \| None`                      |
> | `init_var`              | 控制字段是否仅作为 Dataclass 的初始化参数使用，初始化完成后不作为普通实例字段保存                  | `bool \| None`                      |
> | `kw_only`               | 控制 Dataclass 初始化时，该字段是否必须通过关键字参数传入，禁止使用位置参数                     | `bool \| None`                      |

下面用一个模型集中展示常见参数：

```python
from typing import Annotated
from uuid import UUID, uuid4

from pydantic import BaseModel, Field

class Student(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    name: str = Field(min_length=1, max_length=30, description="学生姓名")
    age: int = Field(default=18, ge=0, le=150, validate_default=True)
    username: str = Field(
        validation_alias="user_name",
        serialization_alias="username",
        pattern=r"^[a-zA-Z0-9_]+$",
    )

student = Student(
    name="林同学",
    user_name="lin_01",
)

student.model_dump(by_alias=True)
```


## 3. 使用 Annotated

`Field` 可以直接写在字段赋值位置，也可以通过 `Annotated` 附加到类型上。下面两种写法表达相同的年龄约束：

```python
from pydantic import BaseModel, Field

class User(BaseModel):
    age: int = Field(ge=0, le=150)
```

```python
from typing import Annotated
from pydantic import BaseModel, Field

class User(BaseModel):
    age: Annotated[int, Field(ge=0, le=150)]
```

`Annotated` 的主要用途，是把约束放到嵌套类型的具体位置，以及把带约束的类型复用到多个字段。

### 3.1 约束嵌套类型（主要作用）

如果直接把 `Field` 写在列表字段后面，长度约束作用于列表本身。要约束列表中的每个整数，需要将 `Field` 放进元素类型的 `Annotated`：

```python
from typing import Annotated
from pydantic import BaseModel, Field

class Student(BaseModel):
    scores: list[
        Annotated[int, Field(ge=0, le=100)]
    ] = Field(min_length=1, max_length=5)
```

### 3.2 复用类型约束

可以把常用约束封装成带元数据的类型别名，再用于多个字段：

```python
from typing import Annotated
from pydantic import BaseModel, Field

Score = Annotated[int, Field(ge=0, le=100)]

class Student(BaseModel):
    math: Score
    english: Score
    physics: Score
    scores: list[Score] = Field(min_length=1, max_length=5)
```

不用 `Annotated` 也可以复用字段配置，但复用的对象和写法不同：

```python
score_field = Field(ge=0, le=100) # `FieldInfo` 配置对象

class Student(BaseModel):
    math: int = score_field
    english: int = score_field
    physics: int = score_field
```





