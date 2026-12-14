# Changelog

本项目遵循语义化版本。

## [0.3.0] - 2026-12-14

### Added

- 异步电机计算：同步转速（`synchronous_speed_rpm`）、转差率（`slip_percent`）、转子转速（`rotor_speed_rpm`）、角速度（`angular_velocity_rad_s`），以及转矩与轴功率互换（`torque_nm`、`shaft_power_w`），含参数校验
- 命令行新增 `motor` 子命令，例如 `ee-toolkit motor 50 4 --rotor-rpm 1440 --power 7.5k`
- 电机公式说明与单元测试

## [0.2.0] - 2026-12-13

### Added

- IEC 60063 标准值系列 E6、E12、E24、E96（`e_series_values`、`STANDARD_SERIES`）
- 按相对误差就近匹配标准值（`nearest_standard_value`），以及电阻、电容、电感专用封装函数
- 用 1–3 只标准电阻串联/并联逼近目标阻值的组合搜索（`resistor_combination`），返回等效阻值与误差百分比
- 命令行新增 `standard`、`standard-values`、`combine` 三个子命令

## [0.1.0] - 2026-12-13

### Added

- SI 前缀解析与格式化
- 电阻串并联和分压计算
- RC、RL 截止频率计算
- RLC 谐振频率和品质因数计算
- 电抗、分贝增益和三相功率计算
- 四环、五环电阻色环识别
- 命令行界面、示例、公式文档和单元测试
