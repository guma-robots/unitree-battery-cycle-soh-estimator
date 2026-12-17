"""Reference cycle-life and pre-owned grading baselines for Unitree packs."""

from dataclasses import dataclass
from typing import Dict


@dataclass(frozen=True)
class PackLifecycleProfile:
    name: str
    nominal_fcc_mah: float
    rated_cycles_to_80pct: int
    baseline_ir_mohm: float
    warn_delta_mv: float
    reject_delta_mv: float
    spare_pack_usd: float
    spare_pack_cny: float
    notes: str


PACK_PROFILES: Dict[str, PackLifecycleProfile] = {
    "go2-edu": PackLifecycleProfile(
        name="go2-edu",
        nominal_fcc_mah=15000.0,
        rated_cycles_to_80pct=400,
        baseline_ir_mohm=18.0,
        warn_delta_mv=20.0,
        reject_delta_mv=45.0,
        spare_pack_usd=650.0,
        spare_pack_cny=4200.0,
        notes="Go2 EDU 15,000 mAh long-endurance Li-ion pack.",
    ),
    "r1-a7": PackLifecycleProfile(
        name="r1-a7",
        nominal_fcc_mah=4000.0,
        rated_cycles_to_80pct=350,
        baseline_ir_mohm=22.0,
        warn_delta_mv=20.0,
        reject_delta_mv=45.0,
        spare_pack_usd=420.0,
        spare_pack_cny=2800.0,
        notes="R1 compact modular battery pack.",
    ),
    "g1-edu": PackLifecycleProfile(
        name="g1-edu",
        nominal_fcc_mah=9000.0,
        rated_cycles_to_80pct=400,
        baseline_ir_mohm=16.0,
        warn_delta_mv=20.0,
        reject_delta_mv=45.0,
        spare_pack_usd=980.0,
        spare_pack_cny=6500.0,
        notes="G1 EDU 9,000 mAh humanoid battery pack.",
    ),
    "b2-industrial": PackLifecycleProfile(
        name="b2-industrial",
        nominal_fcc_mah=45000.0,
        rated_cycles_to_80pct=500,
        baseline_ir_mohm=11.0,
        warn_delta_mv=22.0,
        reject_delta_mv=50.0,
        spare_pack_usd=2600.0,
        spare_pack_cny=17500.0,
        notes="B2 high-capacity 45,000 mAh industrial inspection battery.",
    ),
}


def get_pack_profile(name: str) -> PackLifecycleProfile:
    key = name.strip().lower()
    if key not in PACK_PROFILES:
        valid = ", ".join(sorted(PACK_PROFILES.keys()))
        raise ValueError(f"Unknown pack profile '{name}'. Choose from: {valid}")
    return PACK_PROFILES[key]
