<div align="center">

<img src="assets/banner.zh-CN.svg" alt="HandoffRefForge · 两个 v1 制品分别解析到不同的生产任务" width="100%">

**核对制品交接中的运行来源，确保指标与模型权重来自指定训练任务。**

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/HandoffRefForge/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

相同的版本号无法确定训练来源。将指标和检查点一并交付前，先核对各个槽位绑定的生产任务。

## 一分钟上手 · 指标对应的真是这份权重吗

两次已完成的运行各自提供了有效的 v1 产物。增加 `"same_run":[["scores","weights"]]`，即可发现指标文件与模型权重来自不同运行。

在仓库根目录使用 Python 3.11+，无需安装。

```bash
python handoffrefforge.py examples/mixed_producers.json --json
```

[完整输入](examples/mixed_producers.json) · [完整报告](examples/mixed_producers.report.json) · 退出码 `1` · `details.violations`

```json
[{"reason": "mixed_producers", "slot_runs": {"scores": "train-1", "weights": "train-2"}}]
```

每组至少包含两个不同的必需槽位。已解析槽位即使产物类型不同，也须来自同一运行。要锁定单个槽位，可在其 `required` 记录中填写 `producer`。无法解析的绑定仍保留各自的错误。`resolved` 只统计单项成功数，因此组检查失败时仍可能很高。核验依据是声明的来源信息。

<img src="assets/demo.zh-CN.svg" alt="mixed_producers.json 的终端结果及退出码 1" width="100%">

## 为什么用 HandoffRefForge

- 上游尚未完成。
- 绑定指向旧版本。
- 指标槽收到错误类型的产物。

<img src="assets/concept.zh-CN.svg" alt="两个 v1 制品分别解析到不同的生产任务" width="100%">

指标引用 `m` 来自 `train-1`，模型引用 `w` 来自 `train-2`。**两个槽位都能解析**，但未满足 `same_run` 同源条件。

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python handoffrefforge.py examples/clean.json
python -m pip install .
handoffrefforge examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
handoffrefforge examples/flagged.json
```

## 工作原理

每个必需槽位必须恰好对应一件产物。先核对 ID、版本是否完全一致及类型是否符合要求，再确认生产任务存在且状态为 `completed`。缺失或多余的槽位、不兼容的产物、无法解析的生产任务都列为违规。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

```python
import json
from pathlib import Path
from handoffrefforge import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["runs"][0]["status"] = "failed"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

预期摘要

```json
{
  "required_slots": 1,
  "resolved": 0,
  "violations": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
handoffrefforge examples/clean.json --json > report.json
```

## 输入与输出

`runs` 每项给出 `id` 和 `status`（`completed`、`failed` 或 `running`）。`artifacts` 每项给出 `id`、`version`、`kind` 和 `run`。`required` 至少列出一组 `slot` 和 `kind`。`bindings` 每项给出 `slot`、`artifact` 和 `version`。字段使用非空字符串。同一列表内的 ID 或槽位重复属于输入错误。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `runs` | 数组 (1) | 数组 (1) |
| `artifacts` | 数组 (1) | 数组 (1) |
| `required` | 数组 (1) | 数组 (1) |
| `bindings` | 数组 (1) | 数组 (1) |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `required_slots` | `1` | `1` |
| `resolved` | `1` | `0` |
| `violations` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
handoffrefforge [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

仅核对所给清单和运行状态，不验证文件内容、哈希值或证据真实性，也不会执行或发送交接任务。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
