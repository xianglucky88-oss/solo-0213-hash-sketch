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

## 带水位线的事件时间窗口

```python
from hash_sketch.config import Layout
from hash_sketch.window import EventWindow
from hash_sketch.window_layout import WindowLayout

layout = WindowLayout(bucket_width=10, bucket_count=8, frequency=Layout(128, 4))
window = EventWindow(layout, watermark=30)
window.add(23, b'token', 3)
report = window.query(20, 30, keys=[b'token'])
print(report.mass, report.distinct, report.candidates)
```

查询使用左闭右开区间，两个端点都必须对齐桶边界，并且只覆盖保留范围内已结束的桶。已保留桶可接收迟到记录，写入时失效有关的聚合摘要。水位线单调前进，跳跃后淘汰过期桶。质量是权重之和，基数由 HyperLogLog 估计，频次区间结合 Count-Min 上界与 Misra–Gries 界限。合并适用于水位线和布局相同的互不重叠输入分片。候选列表可随合并顺序变化，返回区间始终覆盖对应真值。

主桶和二幂区间缓存分别最多保留 `bucket_count` 个摘要，布局按两者合计最多 2,000,000 个逻辑单元校验。设保留桶数为 `K`，一次冷查询最多合并 `O(K)` 个桶，区间摘要命中后只需拼接 `O(log K)` 个块，写入时扫描缓存索引至多 `O(K)` 项。

## Linux

在仓库根目录使用 Python 3.11.2 执行 `python3 -B -m unittest discover -s tests -v`。只用标准库。

```sh
docker build -t hash-sketch .
docker run --rm --network none hash-sketch
```
