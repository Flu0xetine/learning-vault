# Dataset 与 DataLoader

`Dataset` 和 `DataLoader` 都来自 `torch.utils.data`

- **`Dataset` 是自定义数据集的基类。** 写 `class MyDataset(Dataset):` 时，可以通过 `__len__` 定义样本数量，通过 `__getitem__` 定义如何按索引取出一条样本。
- **`DataLoader` 是通常直接实例化的加载器类，不需要自定义。** 创建 `DataLoader(dataset, batch_size=32)` 时，把数据集对象传给它，随后就可以逐批迭代样本。

## transform 怎样处理一张图片？

`transform` 是传给 Dataset 的可调用对象，规定一条样本要经过哪些预处理。以 RGB 图片分类为例，可以用 `Compose` 把多个操作按执行顺序组合起来：

```python
from torchvision import transforms

train_transform = transforms.Compose([
    transforms.Resize((64, 64)),              # 统一高和宽
    transforms.RandomHorizontalFlip(p=0.5),   # 以 50% 的概率左右翻转
    transforms.ToTensor(),                    # 将 PIL 图片转为张量
])
```

**创建与调用发生在两个时刻。** 上面的代码创建了处理流程。创建 Dataset 时，用 `self.transform = transform` 保存传入的流程。访问 `dataset[i]` 时，`__getitem__` 读取第 i 张图片，再执行 `image = self.transform(image)`，最后返回处理好的图片和标签。

对于普通的 8 位 RGB 图片，经过这三步后，单张图片的形状为 `[3, 64, 64]`（通道、高、宽）。`ToTensor()` 会将像素值除以 255，把原来的整数范围 `0～255` 转为浮点数范围 `[0, 1]`。

训练时，每次取图都会重新决定是否翻转，因此同一张图在不同轮次可能呈现不同朝向。验证和测试时通常只保留 `Resize` 和 `ToTensor`，让同一张图每次得到一致的输入。

**其他类型的样本也可以使用 transform。** 在自定义 Dataset 里，`transform` 是自己接收和调用的参数。比如文本 Dataset 可以传入 `transform=str.strip`，取样时执行 `text = self.transform(text)` 就会去掉首尾空白。具体能处理哪种数据，取决于传入的函数；上例的 `Resize` 和 `RandomHorizontalFlip` 用于图像。

## 一个样本对应一个文件

如果图片按类别分目录存放，可以直接用 `ImageFolder(root, transform=transform)`。要自己实现同样的取样流程，可以继承 `Dataset`，传入图片根目录和可选的 `transform`。

**初始化 `__init__`**

1. 收集所有样本的文件路径，保存为列表。
2. 整理类别列表，固定顺序，再用 `enumerate` 建立“类别名 → 整数标签”的映射。

这个实现只保存路径和类别映射。单张图片的读取、标签查找和转换都放在取样时做。

**取样 `__getitem__(i)`**

1. 用索引 `i` 取出路径，读取图片。
2. 按数据集的命名规则，从文件名或父目录得到类别名，再查出整数标签。
3. 如果传入了 `transform`，此时调用 `self.transform(image)`。例如，先把 RGB 图片缩放到 64 × 64，再用 `ToTensor()` 得到形状为 `[3, 64, 64]` 的张量。
4. 返回 `(image, label)`。

## 样本保存在 CSV 中

若每行是一条样本，且数值数据能放入内存，可以在 `__init__` 中用 pandas 读取 CSV，把特征列和标签列分别转成张量。这样，`__getitem__(i)` 只需返回 `(features[i], labels[i])`。图片示例按需读文件，这里的 CSV 示例在初始化时一次读入。

## 从单个样本到一个批次

训练时通常用一批样本更新一次模型参数。把 Dataset 传给 PyTorch 的 `DataLoader`，用 `batch_size` 指定每批的样本数即可。例如，`DataLoader(dataset, batch_size=32)` 每批最多取 32 条样本。

对于上面的可索引 Dataset，可以用一行伪代码理解组批过程：

```python
batch = collate_fn([dataset[i] for i in indices])
```

采样器决定访问顺序，批采样器把索引分成一组组的 `indices`。取出一组样本后，默认的 `collate_fn` 会分别整理图片和标签：32 张同尺寸图片得到 `[32, 3, 64, 64]` 的张量，对应的整数标签组成 `[32]` 的张量。采样、分批和组批都能复用，所以通常直接使用 PyTorch 提供的 DataLoader。

## 什么时候需要自定义 DataLoader 的行为？

例如，文本序列可能长短不同：

```python
dataset[0]  # tensor([1, 2, 3])
dataset[1]  # tensor([4, 5])
dataset[2]  # tensor([6, 7, 8, 9])
```

默认的组批方式无法把这些序列直接堆叠成一个二维张量。可以给 DataLoader 传入自定义的 `collate_fn`：它接收本批的样本，将较短序列填充到本批最长序列的长度，再堆叠起来。上面三条序列组批后，张量形状为 `(3, 4)`。
