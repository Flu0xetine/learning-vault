自动类型转换
严格模式：字段级、使用严格类型，模型级，


- **宽松模式**：允许较多预定义的类型转换。
- **严格模式**：只允许更有限的类型转换，并非所有。


捕获异常：
try:
    student = Student(
        name="Alice",
        age=-1,
        score=120
    )

except ValidationError as e:
    print(e)

解析异常：
|方法|返回类型|作用|
|---|---|---|
|`str(e)`|str|可读的错误描述|
|`e.errors()`|list[dict]|结构化错误信息|
|`e.error_count()`|int|错误数量|
|`e.json()`|str|JSON 格式的错误信息|

