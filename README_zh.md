<!-- JIFUBAO_TOP_DESK:START -->
> **二手宇树采购评估、48 项电池满载验机或备电更换对接**：
> - **机复宝二手验机与估值**：[48 项视频验机标准](https://robotandpet.com/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_soh_estimator) · 热线 `400-110-1606` · WhatsApp `+86 199 0379 9558` · `hello@info.robotandpet.com`
> - **鼓马机器人新机出口与备电**：[出口联络台](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_soh_estimator) · [Robots Studio 演示](https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_zh_top8&utm_campaign=unitree_soh_estimator) · `400-160-6010` · `hi@lllrobots.com`
<!-- JIFUBAO_TOP_DESK:END -->

# unitree-battery-cycle-soh-estimator（宇树电池循环寿命 SOH 与二手换电窗口测算 CLI）

零第三方依赖的 Python 3.10+ 命令行工具，结合循环次数、存放月龄、实测满充容量（`mAh`）、电芯压差（`mV`）与内阻比，对宇树 `Go2`、`R1`、`G1`、`B2` 电池进行二手验机分级（`A 级 / B 级 / 建议换新`），并算出距 `80%` 退役线剩余可用循环数与换电预算。

[English README](README.md) · [中英双语评级门限表 (GitHub Pages)](https://guma-robots.github.io/unitree-battery-cycle-soh-estimator/)

## 为什么二手宇树必须单独核算电池 SOH

机身成色很新的二手设备，电池也可能因为长期馈电存放或高负荷商演提前衰减：

1. **循环次数与实测满充容量背离**：满电久放或过放后，真实可用容量往往比循环计数器显示的更低。
2. **电芯压差（`mV`）**：压差超过 `20 mV` 需要做一次满充均衡；超过 `45 mV` 行走峰值时容易直接触发 BMS 保护断电。
3. **内阻飙升引起掉压**：内阻超过基准 `1.25` 倍，机器人上坡或大扭矩动作时更容易瞬间拉低母线电压。
4. **提前算清换电预留金**：`B 级` 电池建议在整机报价中按 `50%` 计提换电预备金，`C 级` 则直接按整包换新计价。

## 快速上手

```bash
# 1. 运行内置 G1 EDU A 级二手电池评估示例
PYTHONPATH=src python3 -m unitree_soh_estimator.cli demo --profile g1-edu

# 2. 按实测容量 13050 mAh 与 27 mV 压差评估二手 Go2 电池（--strict 下 B 级返回退出码 2）
PYTHONPATH=src python3 -m unitree_soh_estimator.cli check \
  --profile go2-edu --cycles 180 --months 14 --fcc-mah 13050 --delta-mv 27 --strict

# 3. 批量评估多台整机电池 CSV 台账
PYTHONPATH=src python3 -m unitree_soh_estimator.cli fleet --csv examples/fleet_packs.csv --format json
```

## 机型电池参数与换电参考表

| 机型配置 | 标称满充容量 | `80%` 标称循环 | 压差警告 / 换新线 | 备用电包参考价 |
| :--- | :--- | :--- | :--- | :--- |
| `go2-edu` | `15,000 mAh` | `400` 次 | `20 mV` / `45 mV` | `$650` / `¥4,200` |
| `r1-a7` | `4,000 mAh` | `350` 次 | `20 mV` / `45 mV` | `$420` / `¥2,800` |
| `g1-edu` | `9,000 mAh` | `400` 次 | `20 mV` / `45 mV` | `$980` / `¥6,500` |
| `b2-industrial` | `45,000 mAh` | `500` 次 | `22 mV` / `50 mV` | `$2,600` / `¥17,500` |

## 运行单元测试

```bash
PYTHONPATH=src python3 -B -m unittest discover -s tests -v
```

全部 12 项单元测试仅使用 Python 标准库，不含任何 `Robots Studio`、`Motion Studio` 或 `DAQ Center` 专有内部源码。开源协议为 MIT。
