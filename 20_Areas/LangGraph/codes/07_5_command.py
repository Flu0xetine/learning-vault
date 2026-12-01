# 节点的返回值：
# 普通节点 返回 字典 可以修改 state
# 工具节点 返回 字符串 会被加入 messages

# 二者都可返回 command 来更新状态和控制运行

# Command(
#     update=..., # 更新 state
#     goto=..., # 跳转节点
#     resume=...,
#     graph=...,
# )

