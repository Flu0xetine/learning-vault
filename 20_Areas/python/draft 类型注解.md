**本质上，类型注解是一种结构化的元数据（Metadata）。Python 提供了声明和读取这些元数据的机制，而具体如何使用这些元数据，则交给开发者和第三方框架决定。**
**Python 默认不会根据类型注解强制执行类型检查，但类型注解本身是程序可以访问的信息。**

类型注解的使用方式

### 变量类型注解

```
name: str = "Alice"
age: int = 18
height: float = 1.75
is_student: bool = True
```

### 函数类型注解

```
def add(a: int, b: int) -> int:    return a + b
```

- `a: int` 表示参数 a 期望为整数。
- `b: int` 表示参数 b 期望为整数。
- `-> int` 表示函数期望返回整数。

### 类属性类型注解

```
class User:    name: str    age: int
```

注意，这里仅声明了属性的预期类型，并没有给属性赋值，也不会自动生成初始化方法。

### 容器类型注解

```
numbers: list[int] = [1, 2, 3]scores: dict[str, int] = {"Alice": 90, "Bob": 80}point: tuple[int, int] = (10, 20)names: set[str] = {"Alice", "Bob"}
```

### 联合类型注解（Python 3.10+）

```
value: int | str = 18       # 可以是整数或字符串age: int | None = None      # 可以是整数或 None
```