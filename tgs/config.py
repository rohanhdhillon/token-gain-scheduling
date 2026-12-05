"""Experiment definitions. Delays count actual U-Net calls, starting at zero."""
from dataclasses import dataclass
import math
import re


@dataclass(frozen=True)
class Baseline:
    method: str
    steps: int
    cfg: float
    delay: int

    def __post_init__(self):
        if self.method not in ("a", "b", "c", "d"):
            raise ValueError("method must be a, b, c or d")
        if self.steps < 1 or not 0 <= self.delay <= self.steps:
            raise ValueError("require positive steps and delay between zero and steps")
        if not math.isfinite(self.cfg) or self.cfg < 1:
            raise ValueError("use cfg=1 for a single conditional prediction")
        if self.method == "c" and self.cfg != 1 or self.method in "abd" and self.cfg <= 1:
            raise ValueError("only baseline c uses single-pass inference")

    @property
    def scheduler(self):
        return {"a": "pndm", "b": "dpmpp", "c": "lcm", "d": "lcm"}[self.method]

    @property
    def key(self):
        return f"{self.method}-{self.scheduler}-k{self.steps}-cfg{self.cfg:g}-delay{self.delay}"


@dataclass(frozen=True)
class Schedule:
    """Token-Gain Scheduling: single-pass LCM sampling with per-step subject-token gains.

    gains holds one shared gain per step, or one (key, value) pair per step for
    TGS-2K. With per_subject, each step instead holds one shared gain per subject, in
    prompt order (a one-subject prompt uses the first). The gains replace both CFG and
    the delay, so cfg is 1 and delay is unused.
    """
    name: str
    gains: tuple
    method: str = "tgs"
    cfg: float = 1.0
    delay: int = 0
    per_subject: bool = False

    def __post_init__(self):
        if not re.fullmatch(r"[A-Za-z0-9_.]+", self.name):
            raise ValueError("schedule names may use letters, digits, '_' and '.' only")
        rows = [tuple(g) if isinstance(g, (list, tuple)) else (g,) for g in self.gains]
        if not rows or len({len(r) for r in rows}) != 1 or len(rows[0]) not in (1, 2):
            raise ValueError("give one gain or one (key, value) pair per step, the same form at every step")
        if not all(isinstance(x, (int, float)) and math.isfinite(x) for r in rows for x in r):
            raise ValueError("gains must be finite numbers")
        if self.method != "tgs" or self.cfg != 1:
            raise ValueError("schedules are single-pass: method 'tgs' with cfg 1")
        object.__setattr__(self, "gains", tuple(tuple(map(float, r)) if len(r) == 2 else float(r[0])
                                                for r in rows))

    @property
    def steps(self):
        return len(self.gains)

    @property
    def scheduler(self):
        return "lcm"

    @property
    def key(self):
        return f"tgs-lcm-k{self.steps}-{self.name}"


def preset(method, steps=None, cfg=None, delay=None):
    default_steps, default_cfg = {
        "a": (50, 5.0), "b": (10, 5.0), "c": (4, 1.0), "d": (4, 1.5)
    }[method]
    steps = default_steps if steps is None else steps
    # Match the proposal's 11/50 layout-only phase, rounded to the nearest step.
    delay = (11 * steps + 25) // 50 if delay is None else delay
    return Baseline(method, steps, default_cfg if cfg is None else cfg, delay)


def matrix():
    return [
        preset("a"),
        *(preset("b", k) for k in (10, 15, 20)),
        *(preset("c", k) for k in (4, 6, 8)),
        *(preset("d", k, cfg) for k in (4, 6, 8) for cfg in (1.5, 2.0)),
    ]
