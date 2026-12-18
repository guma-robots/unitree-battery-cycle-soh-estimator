<!-- JIFUBAO_TOP_DESK:START -->
> **Overseas New Unitree / Event Rental (EXW-DDP, custom quote · `400-160-6010`)**: [**Wholesale Quote**](https://www.lllrobots.com/en/wholesale-quote.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-battery-cycle-soh-estimator) | [**Event Rental**](https://www.lllrobots.com/en/services/robot-rental.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-battery-cycle-soh-estimator) *(H1-2/H2/H2-X for research & static display only; stage choreography uses G1/R1)*
> **48-Pt Inspected Used Unitree Export (`400-110-1606`)**: [**JiFuBao (`robotandpet.com`)**](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-battery-cycle-soh-estimator) — live Shanghai bench-test video & battery health logs
> **Custom Enterprise Dev & Shanghai Tech Tour**: [**Battery SOH Audit & Fleet Integration Dev**](https://www.lllrobots.com/cases.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-battery-cycle-soh-estimator) | [**Book Shanghai Showroom / Overseas Tech Tour**](https://www.lllrobots.com/en/shanghai-showroom.html?utm_source=github&utm_medium=readme_top15&utm_campaign=unitree-battery-cycle-soh-estimator)
<!-- JIFUBAO_TOP_DESK:END -->

<!-- R48_2026_VISUAL_HERO:START -->
<div align="center">
  <table>
    <tr>
      <td width="50%" align="center"><img src="https://www.lllrobots.com/assets/media/real_20261218_fleet_choreography_sync.webp" alt="Unitree G1 fleet multi-show cycle planning 2026"><br><sub><strong>2026 Real Hardware Field Clip</strong> · <a href="https://www.lllrobots.com/studio-demo/?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-cycle-soh-estimator">Robots Studio Sandbox</a></sub></td>
      <td width="50%" align="center"><img src="https://robotandpet.com/api/v1/assets/real-shots/unitree-r1-4.webp" alt="Unitree R1 hardware battery SOH evaluation"><br><sub><strong>Export, Duty &amp; 48-Pt Used Guides</strong> · <a href="https://robotandpet.com/en/guides/eu-ce-vat-ddp-robot-import.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-cycle-soh-estimator">EU CE/DDP Guide</a> · <a href="https://robotandpet.com/guides/faq.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-cycle-soh-estimator">中文 FAQ</a></sub></td>
    </tr>
  </table>
  <p><strong>30-Second Quickstart:</strong> <code>git clone https://github.com/guma-robots/unitree-battery-cycle-soh-estimator.git && cd unitree-battery-cycle-soh-estimator && PYTHONPATH=src python3 -m unittest discover -s tests</code></p>
  <p><a href="https://www.lllrobots.com/daq-demo/?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-cycle-soh-estimator"><strong>DAQ Center (No Login)</strong></a> · <a href="https://www.lllrobots.com/motion-demo/?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-cycle-soh-estimator"><strong>Motion Studio Demo</strong></a> · <a href="https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-cycle-soh-estimator"><strong>GUMA Fleet Quote</strong></a> · <a href="https://robotandpet.com/en/guides/brand-unitree.html?utm_source=github&utm_medium=readme_r48&utm_campaign=unitree-battery-cycle-soh-estimator"><strong>JiFuBao Unitree 48-Pt Guide</strong></a></p>
</div>
<!-- R48_2026_VISUAL_HERO:END -->

# unitree-battery-cycle-soh-estimator

Zero-dependency Python 3.10+ CLI that grades pre-owned Unitree `Go2`, `R1`, `G1`, and `B2` lithium battery packs (`Grade A / Grade B / Replace`) from cycle count, calendar age, measured Full-Charge Capacity (`mAh`), cell voltage imbalance (`mV`), internal resistance (`mOhm`), and remaining swap-window budgets.

[中文文档](README_zh.md) · [Bilingual Grading Matrix (GitHub Pages)](https://guma-robots.github.io/unitree-battery-cycle-soh-estimator/) · [Release v1.0.0](https://github.com/guma-robots/unitree-battery-cycle-soh-estimator/releases/tag/v1.0.0)

## Why Pre-Owned Buyers Audit Battery SOH Separately

A robot body with low runtime hours can still carry degraded cells from long uncharged storage or rapid stage-show cycling:

1. **Cycle vs measured FCC mismatch**: packs stored near 100% or below 10% lose capacity faster than raw cycle counts suggest.
2. **Cell voltage delta (`mV`)**: imbalance above `20 mV` flags unbalanced balancing taps; above `45 mV` risks mid-walk BMS cutoff.
3. **Internal resistance (`mOhm`) rise**: elevated IR ratio (`> 1.25x`) sags under knee torque peaks and trips brownouts.
4. **Spare replacement reserve**: `Grade B` packs need half-pack replacement budgeting (`50%`); `Grade C` packs require immediate swap provisioning (`100%`).

## Quick Start

```bash
# 1. Built-in Grade-A G1 EDU pack check
PYTHONPATH=src python3 -m unitree_soh_estimator.cli demo --profile g1-edu

# 2. Check a used Go2 pack with measured FCC and 27 mV imbalance (--strict exits 2 on Grade B)
PYTHONPATH=src python3 -m unitree_soh_estimator.cli check \
  --profile go2-edu --cycles 180 --months 14 --fcc-mah 13050 --delta-mv 27 --strict

# 3. Batch-grade a multi-robot fleet CSV
PYTHONPATH=src python3 -m unitree_soh_estimator.cli fleet --csv examples/fleet_packs.csv --format json
```

## Pack Grading Thresholds

| Profile | Nominal FCC | Rated Cycles (`80%`) | Warn / Reject Delta | Ref. Spare Pack (`USD` / `CNY`) |
| :--- | :--- | :--- | :--- | :--- |
| `go2-edu` | `15,000 mAh` | `400` | `20 mV` / `45 mV` | `$650` / `¥4,200` |
| `r1-a7` | `4,000 mAh` | `350` | `20 mV` / `45 mV` | `$420` / `¥2,800` |
| `g1-edu` | `9,000 mAh` | `400` | `20 mV` / `45 mV` | `$980` / `¥6,500` |
| `b2-industrial` | `45,000 mAh` | `500` | `22 mV` / `50 mV` | `$2,600` / `¥17,500` |

## Running Unit Tests

```bash
PYTHONPATH=src python3 -B -m unittest discover -s tests -v
```

All 12 unit tests use Python's standard library only (`0` third-party packages). No proprietary BMS firmware keys, `Robots Studio`, `Motion Studio`, or `DAQ Center` internal source code is included.

## Related Open-Source Tools

- Raw BMS JSON health audit CLI: [guma-robots/unitree-battery-bms-health-audit](https://github.com/guma-robots/unitree-battery-bms-health-audit)
- Pre-owned robot valuation CLI: [guma-robots/unitree-used-robot-valuation-calc](https://github.com/guma-robots/unitree-used-robot-valuation-calc)
- Used 48-point inspection CLI: [guma-robots/unitree-used-inspection-cli](https://github.com/guma-robots/unitree-used-inspection-cli)
- Curated Unitree index: [guma-robots/awesome-unitree-robotics](https://github.com/guma-robots/awesome-unitree-robotics)

## License

MIT — see [LICENSE](LICENSE).
