# Unitree Battery SOH & Pre-Owned Grading Matrix (EN / ZH)

Reference thresholds for `guma-robots/unitree-battery-cycle-soh-estimator` (`v1.0.0`, MIT).

| Gate / 检查项 | Grade A (`PASS`, 0% Reserve) | Grade B (`WARN`, 50% Reserve) | Replace (`REJECT`, 100% Reserve) |
| :--- | :--- | :--- | :--- |
| Battery SOH % | `>= 90.0%` | `82.0% <= SOH < 90.0%` | `< 82.0%` |
| Cell Voltage Delta | `<= 20–22 mV` | `20–22 < delta <= 45–50 mV` | `> 45–50 mV` |
| Internal Resistance | `<= 1.25x` baseline | `1.25x < IR <= 1.60x` | `> 1.60x` baseline |
| Physical Integrity | Intact pack (`swelling=false`) | Minor cosmetic scuffing | Physical swelling (`swelling=true`) |

## Pre-Owned Inspection & Spare Battery Links

- Pre-Owned 48-Pt Video Inspection: [JiFuBao (`robotandpet.com`)](https://robotandpet.com/en/guides/48-point-video-inspection.html?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_soh_estimator) · `400-110-1606` · WhatsApp `+86 199 0379 9558` · `hello@info.robotandpet.com`
- New Unitree Export & Spare Packs: [GUMA Robots (`lllrobots.com`)](https://www.lllrobots.com/en/contact.html?utm_source=github&utm_medium=pages_doc&utm_campaign=unitree_soh_estimator) · `400-160-6010` · `hi@lllrobots.com`
