"""Runtime settings, read from environment variables (see .env.example)."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

# GPU model names exactly as the API spells them, grouped by refresh tier.
# Tier A: high-value datacenter / pro cards (smaller supply, refreshed often).
# Tier B: large consumer pools (many offers, refreshed less often to fit the row quota).
DEFAULT_TIER_A = [
    "H100 SXM", "H100 PCIE", "H100 NVL", "H200", "H200 NVL", "B200",
    "L40S", "RTX PRO 6000 WS", "RTX PRO 6000 S", "RTX PRO 6000 Max-Q",
    "A100 PCIE", "A100 SXM4",
]
DEFAULT_TIER_B = ["RTX 3090", "RTX 3090 Ti", "RTX 4090", "RTX 4090D", "RTX 5090", "RTX 5090D"]

# Analytical families (Phase 3 comparisons) -> regex over gpu_name.
GPU_FAMILIES = {
    "RTX 3090": r"^RTX 3090( Ti)?$",
    "RTX 4090": r"^RTX 4090D?$",
    "RTX 5090": r"^RTX 5090D?$",
    "RTX PRO 6000": r"^RTX PRO 6000",
    "L40S": r"^L40S$",
    "A100": r"^A100 (PCIE|SXM4)$",
    "H100": r"^H100 (SXM|PCIE|NVL)$",
    "H200": r"^H200( NVL)?$",
    "B200": r"^B200$",
}


def _env_list(name: str, default: list[str]) -> list[str]:
    raw = os.environ.get(name)
    if not raw:
        return list(default)
    return [x.strip() for x in raw.split(",") if x.strip()]


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    return float(raw) if raw not in (None, "") else default


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    return int(raw) if raw not in (None, "") else default


@dataclass
class Settings:
    api_url: str = "https://console.vast.ai/api/v0"
    api_key: str | None = field(default=None, repr=False)  # never printed
    data_dir: Path = Path("data")
    interval_seconds: int = 900
    daily_row_quota: int = 20000          # measured in Phase 1
    quota_reserve_fraction: float = 0.10  # kept free for manual queries / safety
    max_rows_per_cycle: int = 180
    band_limit: int = 32                  # rows requested per band; a full band is split
    min_band_rows_to_merge: int = 6       # adjacent bands both below this are merged
    request_pause_seconds: float = 1.2    # spacing between calls (per-endpoint interval limit)
    request_timeout: tuple[float, float] = (10.0, 30.0)
    max_retries: int = 5
    tier_a: list[str] = field(default_factory=lambda: list(DEFAULT_TIER_A))
    tier_b: list[str] = field(default_factory=lambda: list(DEFAULT_TIER_B))
    tier_a_interval_hours: float = 3.0
    tier_b_interval_hours: float = 12.0
    redact_fields: tuple[str, ...] = ("public_ipaddr",)
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            api_url=os.environ.get("VAST_API_URL", cls.api_url),
            api_key=os.environ.get("VAST_API_KEY") or None,
            data_dir=Path(os.environ.get("GPUMI_DATA_DIR", "data")),
            interval_seconds=_env_int("GPUMI_INTERVAL_SECONDS", 900),
            daily_row_quota=_env_int("GPUMI_DAILY_ROW_QUOTA", 20000),
            quota_reserve_fraction=_env_float("GPUMI_QUOTA_RESERVE_FRACTION", 0.10),
            max_rows_per_cycle=_env_int("GPUMI_MAX_ROWS_PER_CYCLE", 180),
            band_limit=_env_int("GPUMI_BAND_LIMIT", 32),
            request_pause_seconds=_env_float("GPUMI_REQUEST_PAUSE_SECONDS", 1.2),
            tier_a=_env_list("GPUMI_TIER_A", DEFAULT_TIER_A),
            tier_b=_env_list("GPUMI_TIER_B", DEFAULT_TIER_B),
            tier_a_interval_hours=_env_float("GPUMI_TIER_A_INTERVAL_HOURS", 3.0),
            tier_b_interval_hours=_env_float("GPUMI_TIER_B_INTERVAL_HOURS", 12.0),
            log_level=os.environ.get("GPUMI_LOG_LEVEL", "INFO"),
        )

    @property
    def usable_daily_rows(self) -> int:
        return int(self.daily_row_quota * (1 - self.quota_reserve_fraction))
