# 公式说明

除特别说明外，所有输入和输出均使用 SI 单位。

## RC 滤波器

一阶 RC 低通或高通滤波器的 -3 dB 截止频率为：

```text
fc = 1 / (2πRC)
```

其中 `R` 的单位为欧姆（Ω），`C` 的单位为法拉（F），`fc` 的单位为赫兹（Hz）。

## RL 滤波器

一阶 RL 滤波器的 -3 dB 截止频率为：

```text
fc = R / (2πL)
```

其中 `L` 的单位为亨利（H）。

## RLC 谐振

理想 LC/RLC 电路的谐振频率为：

```text
f0 = 1 / (2π√(LC))
```

串联 RLC 电路的品质因数为：

```text
Q = √(L/C) / R
```

并联 RLC 电路的品质因数为：

```text
Q = R√(C/L)
```

## 分压器

```text
Vout = Vin × Rbottom / (Rtop + Rbottom)
```

该公式假设输出端没有额外负载；如果负载与 `Rbottom` 并联，应先计算等效电阻。

## 三相功率

对于平衡三相负载：

```text
S = √3 × VL × IL
P = S × cosφ
Q = S × sinφ
```

其中 `VL` 是线电压，`IL` 是线电流，`S`、`P`、`Q` 分别为视在功率、有功功率和无功功率。

## 分贝增益

电压增益：

```text
Av(dB) = 20 log10(Vout / Vin)
```

功率增益：

```text
Ap(dB) = 10 log10(Pout / Pin)
```
