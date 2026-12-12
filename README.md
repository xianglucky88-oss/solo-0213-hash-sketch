# Hash Sketch

用于特征频次、训练语料去重分析和事件抽样的可合并流式摘要。哈希参数、底层计数器和估计过程分别由独立模块处理。

```python
from hash_sketch.config import Layout
from hash_sketch.count_sketch import CountSketch

layout = Layout(width=128, rows=5, seed=b'train')
a, b = CountSketch(layout), CountSketch(layout)
a.add(b'token', 7)
b.add(b'token', -2)
print(a.merge(b).estimate(b'token'))  # 5
```

| 需求 | 入口模块 |
| --- | --- |
| 插入型频次、带撤回的频次、候选频次区间 | `count_min`、`count_sketch`、`heavy_hitters` |
| 基数、集合重叠、近邻指纹 | `hll`、`bottom_k` / `jaccard`、`simhash` |
| 成员过滤、事件采样、频次二阶矩、连接量估计 | `bloom`、`reservoir`、`ams`、`join_size` |

特征键和事件 ID 采用 `bytes`，同族合并要求布局与种子兼容。频次和集合估计可能有误差。Count-Min 需要非负增量，Count-Sketch 接受带符号整数。Bloom 查询允许假阳性。Misra–Gries 在不同合并树下可以保留不同候选，`interval` 的上下界覆盖真实频次。对保留中的同 ID 事件，采样器要求载荷一致。

## Linux

在仓库根目录使用 Python 3.11.2 执行 `python3 -B -m unittest discover -s tests -v`。只用标准库。

```sh
docker build -t hash-sketch .
docker run --rm --network none hash-sketch
```
