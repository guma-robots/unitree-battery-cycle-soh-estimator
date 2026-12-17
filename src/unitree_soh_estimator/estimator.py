"""Battery cycle-life SOH, mV delta grading, and spare swap-window estimator."""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass, field
import math
from pathlib import Path
from typing import Any, Dict, List, Optional

from .profiles import PackLifecycleProfile, get_pack_profile


@dataclass
class SohReport:
    pack_id: str
    robot_profile: str
    cycle_count: int
    months_old: int
    measured_fcc_mah: Optional[float]
    cell_delta_mv: float
    ir_ratio: float
    soh_pct: float
    inspection_grade: str  # GRADE_A | GRADE_B | GRADE_C_REPLACE
    remaining_cycles_to_80pct: int
    estimated_months_remaining: float
    recommended_reserve_usd: float
    recommended_reserve_cny: float
    status: str  # PASS | WARN | REJECT
    warnings: List[str] = field(default_factory=list)
    reject_reasons: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    def to_text(self) -> str:
        lines = [
            f"Unitree Battery SOH Assessment [{self.status} | {self.inspection_grade}]",
            f"  Pack / Model     : {self.pack_id} | {self.robot_profile} | cycles={self.cycle_count} | age={self.months_old} mo",
            f"  SOH / Delta / IR : SOH={self.soh_pct:.1f}% | delta={self.cell_delta_mv:.1f} mV | IR ratio={self.ir_ratio:.2f}x",
            f"  Swap Window      : ~{self.remaining_cycles_to_80pct} cycles (~{self.estimated_months_remaining:.1f} mo remaining to 80% floor)",
            f"  Spare Reserve    : ${self.recommended_reserve_usd:,.0f} USD / CNY {self.recommended_reserve_cny:,.0f}",
        ]
        for w in self.warnings:
            lines.append(f"  [WARN]   {w}")
        for r in self.reject_reasons:
            lines.append(f"  [REJECT] {r}")
        return "\n".join(lines)


def _check_finite_nonneg(name: str, val: float) -> None:
    if not math.isfinite(val) or val < 0.0:
        raise ValueError(f"{name} must be finite and >= 0 (got {val}).")


def evaluate_pack(
    profile_name: str,
    *,
    pack_id: str = "pack-01",
    cycle_count: int = 0,
    months_old: int = 0,
    measured_fcc_mah: Optional[float] = None,
    cell_delta_mv: float = 8.0,
    measured_ir_mohm: Optional[float] = None,
    high_temp_events: int = 0,
    deep_discharge_events: int = 0,
    cycles_per_week: float = 4.0,
    pack_swelling: bool = False,
) -> SohReport:
    """Compute battery SOH, inspection grade, remaining cycles, and replacement reserve."""
    prof: PackLifecycleProfile = get_pack_profile(profile_name)

    if cycle_count < 0 or months_old < 0 or high_temp_events < 0 or deep_discharge_events < 0:
        raise ValueError("cycle_count, months_old, and stress event counts must be >= 0.")
    _check_finite_nonneg("cell_delta_mv", cell_delta_mv)
    if not math.isfinite(cycles_per_week) or cycles_per_week <= 0.0:
        raise ValueError("cycles_per_week must be finite and > 0.")

    # Empirical cycle + calendar fade blended with optional measured FCC telemetry
    cycle_fade = (20.0 * (cycle_count / float(prof.rated_cycles_to_80pct)))
    calendar_fade = 0.22 * months_old
    stress_fade = (0.35 * high_temp_events) + (0.45 * deep_discharge_events)
    modeled_soh = max(40.0, min(100.0, 100.0 - cycle_fade - calendar_fade - stress_fade))

    if measured_fcc_mah is not None:
        _check_finite_nonneg("measured_fcc_mah", measured_fcc_mah)
        if measured_fcc_mah <= 0.0:
            raise ValueError("measured_fcc_mah must be > 0.")
        fcc_soh = min(100.0, (measured_fcc_mah / prof.nominal_fcc_mah) * 100.0)
        # Fail-conservative: track the lower of measured FCC SOH or blended cycle model
        soh_pct = min(fcc_soh, (0.65 * fcc_soh + 0.35 * modeled_soh))
    else:
        soh_pct = modeled_soh

    if measured_ir_mohm is not None:
        _check_finite_nonneg("measured_ir_mohm", measured_ir_mohm)
        if measured_ir_mohm <= 0.0:
            raise ValueError("measured_ir_mohm must be > 0.")
        ir_ratio = measured_ir_mohm / prof.baseline_ir_mohm
    else:
        ir_ratio = 1.0 + max(0.0, (100.0 - soh_pct) * 0.025)

    warnings: List[str] = []
    rejects: List[str] = []

    if pack_swelling:
        rejects.append("Physical pack swelling/deformation flagged; retire pack immediately.")

    if soh_pct < 82.0:
        rejects.append(f"SOH {soh_pct:.1f}% < 82.0% pre-owned acceptance floor.")
    elif soh_pct < 90.0:
        warnings.append(f"SOH {soh_pct:.1f}% is below 90.0% Grade-A band; factor battery depreciation into quote.")

    if cell_delta_mv > prof.reject_delta_mv:
        rejects.append(f"Cell imbalance {cell_delta_mv:.1f} mV > {prof.reject_delta_mv:.1f} mV replacement limit.")
    elif cell_delta_mv > prof.warn_delta_mv:
        warnings.append(f"Cell imbalance {cell_delta_mv:.1f} mV > {prof.warn_delta_mv:.1f} mV; run full balance charge cycle.")

    if ir_ratio > 1.60:
        rejects.append(f"Internal resistance ratio {ir_ratio:.2f}x > 1.60x threshold (voltage sag under peak load).")
    elif ir_ratio > 1.25:
        warnings.append(f"Internal resistance elevated ({ir_ratio:.2f}x baseline); test under full-load hover/trot.")

    if cycle_count > int(prof.rated_cycles_to_80pct * 0.85):
        warnings.append(f"Cycle count {cycle_count} approaches rated 80% end-of-service knee ({prof.rated_cycles_to_80pct}).")

    if rejects:
        grade = "GRADE_C_REPLACE"
        reserve_ratio = 1.0
    elif warnings:
        grade = "GRADE_B"
        reserve_ratio = 0.5
    else:
        grade = "GRADE_A"
        reserve_ratio = 0.0

    # Remaining cycles down to 80% SOH floor
    fade_per_cycle = 20.0 / float(prof.rated_cycles_to_80pct)
    headroom_pct = max(0.0, soh_pct - 80.0)
    remaining_cycles = int(round(headroom_pct / fade_per_cycle))
    weeks_rem = remaining_cycles / cycles_per_week
    months_rem = weeks_rem / 4.33

    status = "REJECT" if rejects else ("WARN" if warnings else "PASS")
    return SohReport(
        pack_id=pack_id,
        robot_profile=prof.name,
        cycle_count=cycle_count,
        months_old=months_old,
        measured_fcc_mah=round(measured_fcc_mah, 1) if measured_fcc_mah is not None else None,
        cell_delta_mv=round(cell_delta_mv, 2),
        ir_ratio=round(ir_ratio, 3),
        soh_pct=round(soh_pct, 2),
        inspection_grade=grade,
        remaining_cycles_to_80pct=remaining_cycles,
        estimated_months_remaining=round(months_rem, 1),
        recommended_reserve_usd=round(prof.spare_pack_usd * reserve_ratio, 2),
        recommended_reserve_cny=round(prof.spare_pack_cny * reserve_ratio, 2),
        status=status,
        warnings=warnings,
        reject_reasons=rejects,
    )


def evaluate_fleet_csv(csv_path: str | Path) -> List[SohReport]:
    """Batch-grade a fleet CSV with pack_id, profile, cycle_count, months_old, fcc_mah, delta_mv."""
    p = Path(csv_path)
    rows = [l for l in p.read_text(encoding="utf-8").splitlines() if l.strip() and not l.strip().startswith("#")]
    if not rows:
        raise ValueError(f"Fleet CSV '{p.name}' has no data rows.")
    reader = csv.DictReader(rows)
    reports: List[SohReport] = []
    for row in reader:
        fcc_raw = (row.get("measured_fcc_mah") or "").strip()
        ir_raw = (row.get("measured_ir_mohm") or "").strip()
        reports.append(
            evaluate_pack(
                profile_name=row["profile"],
                pack_id=row.get("pack_id", "pack"),
                cycle_count=int(row["cycle_count"]),
                months_old=int(row.get("months_old", 0)),
                measured_fcc_mah=float(fcc_raw) if fcc_raw else None,
                cell_delta_mv=float(row.get("cell_delta_mv", 10.0)),
                measured_ir_mohm=float(ir_raw) if ir_raw else None,
                cycles_per_week=float(row.get("cycles_per_week", 4.0)),
            )
        )
    return reports
