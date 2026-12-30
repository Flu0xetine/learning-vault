## 4. 字段别名

别名用于模型字段名与外部数据键名不一致的情况。

```python
class User(BaseModel):
    name: str = Field(alias="username")
```

默认情况下，`alias` 同时参与验证输入和序列化输出。序列化时需传 `by_alias=True` 才会输出别名：

```python
user = User(username="Lin")
user.model_dump(by_alias=True)  # {'username': 'Lin'}
```

若输入和输出需要不同名称，可以分开设置：

```python
class User(BaseModel):
    name: str = Field(
        validation_alias="user_name",
        serialization_alias="username",
    )
```

| 参数 | 用途 |
|---|---|
| `alias` | 同时指定验证和序列化别名 |
| `validation_alias` | 只指定验证输入使用的名称；也支持 `AliasChoices`、`AliasPath` 等形式 |
| `serialization_alias` | 只指定序列化输出使用的名称 |
| `alias_priority` | 与模型级别名生成器一起使用时控制优先级 |

字段别名与模型配置（例如是否允许按字段名验证）共同决定实际接受哪些输入键。


