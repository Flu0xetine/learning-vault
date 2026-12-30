
通过继承 `BaseModel` 定义一个数据模型。

不需要 init 因为已经继承了 basemodel

from pydantic import BaseModel, ConfigDict


class User(BaseModel):
    id: int
    name: str = 'Jane Doe'

    model_config = ConfigDict(str_max_length=10)  

默认值，无默认值必填
class User(BaseModel):
    name: str
    age: int = 18
user = User(name="Alice")
print(user)
联合类型

class User(BaseModel):
    name: str
    age: int | None # 允许问none ，但没有默认值不允许为空
user1 = User(name="Alice", age=18)
user2 = User(name="Alice", age=None)

class User(BaseModel):
    name: str
    age: int | None = None # 允许为空


嵌套模型

class Team(BaseModel):
    team_name: str
    members: list[User]



class Address(BaseModel):
    city: str
    street: str
    zip_code: str = Field(pattern=r"^[0-9]{6}$")


class User(BaseModel):
    name: str
    age: int
    address: Address


class Team(BaseModel):
    team_name: str
    members: list[User]


模型的实例化
1.挨个实例化
team = Team(...)
2.传字典
data = {
    "team_name": "AI Research",
    "members": [
        {
            "name": "Alice",
            "age": 18,
            "address": {
                "city": "Beijing",
                "street": "Main Street",
                "zip_code": "100000"
            }
        },
        {
            "name": "Bob",
            "age": 20,
            "address": {
                "city": "Shanghai",
                "street": "Second Street",
                "zip_code": "200000"
            }
        }
    ]
}
user = User(**data)

模型访问
print(team.members[0].address.city)
