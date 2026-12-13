# EE Toolkit

一个零依赖的电气工程计算工具包，面向电气工程及其自动化课程、实验报告和日常电路设计。它既可以作为 Python 库导入，也可以在终端中直接使用。

> EE Toolkit is a dependency-free Python library and command-line tool for common electrical-engineering calculations.

## 功能

- SI 前缀解析与格式化：`10k`、`100n`、`4.7u`、`2M`
- 电阻串联、并联与分压计算
- RC、RL 滤波器截止频率
- RLC 谐振频率与品质因数
- 电容、电感电抗
- 电压增益与功率增益（dB）
- 平衡三相负载的有功、无功和视在功率
- 四环、五环电阻色环识别

## 快速开始

需要 Python 3.10 或更高版本。克隆仓库后，在项目目录运行：

```bash
python -m pip install -e .
```

计算一个 `R = 10 kΩ`、`C = 100 nF` 的 RC 滤波器截止频率：

```bash
ee-toolkit rc 10k 100n
```

输出：

```text
Cutoff frequency: 159.2 Hz
```

其他命令：

```bash
ee-toolkit divider 5 10k 10k
ee-toolkit parallel 1k 1k
ee-toolkit rlc 10m 100n
ee-toolkit three-phase 400 10 0.8
ee-toolkit resistor yellow violet red gold
```

也可以不安装，直接在仓库目录运行：

```bash
PYTHONPATH=src python -m ee_toolkit rc 10k 100n
```

Windows PowerShell：

```powershell
$env:PYTHONPATH = "src"
python -m ee_toolkit rc 10k 100n
```

## 作为 Python 库使用

```python
from ee_toolkit import parse_si_value, rc_cutoff_frequency, format_si

resistance = parse_si_value("10k")
capacitance = parse_si_value("100n")
frequency = rc_cutoff_frequency(resistance, capacitance)

print(format_si(frequency, "Hz"))  # 159.2 Hz
```

## 公式说明

主要公式、变量含义和适用条件见 [docs/formulas.md](docs/formulas.md)。

## 开发与测试

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

项目只使用 Python 标准库，测试同样不依赖第三方包。

## 路线图

- [ ] 标准电阻值（E12/E24）就近匹配
- [ ] 一阶 RC/RL 阶跃响应采样
- [ ] Bode 图数据导出（CSV）
- [ ] 变压器变比与效率计算
- [ ] 电机转速、转矩与功率换算
- [ ] 中英文命令行输出切换

## 参与贡献

欢迎提交 Issue 和 Pull Request。开始之前请阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。如果你在课程或实验中使用了这个工具，也欢迎分享你的使用场景和需要的计算功能。

## 许可证

本项目采用 [MIT License](LICENSE) 开源。
