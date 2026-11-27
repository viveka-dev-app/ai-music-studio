"""Time-based feature response."""

import math


class AttackRelease:
    def __init__(self, attack: float = 0.05, release: float = 0.2):
        self.attack, self.release, self.value = attack, release, 0.0

    def update(self, target: float, dt: float) -> float:
        tau = self.attack if target > self.value else self.release
        self.value += (target - self.value) * (1 - math.exp(-max(dt, 0) / max(tau, 1e-6)))
        return self.value
