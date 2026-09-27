"""Epoch boundaries define growth; validation never terminates training."""
from dataclasses import dataclass, asdict
import math


@dataclass
class GrowthMonitor:
    best: float | None = None
    bad_epochs: int = 0
    last_growth_epoch: int = 0
    events: int = 0

    def observe(self, epoch, loss, cfg):
        if not math.isfinite(loss):
            raise FloatingPointError("Nonfinite clean development loss")
        if self.events == 4:
            return None
        warmup = cfg["training"]["warmup_epochs"]
        growth = cfg["growth"]
        if epoch < warmup:
            return None
        if self.best is None or loss <= self.best - growth["min_delta"]:
            self.best, self.bad_epochs = float(loss), 0
        else:
            self.bad_epochs += 1
        natural = self.bad_epochs >= growth["patience"]
        forced = epoch - self.last_growth_epoch >= growth["force_after_epochs"]
        if natural or forced:
            return {"epoch": epoch, "stage": self.events + 1,
                    "forced_growth": bool(forced and not natural),
                    "natural_plateau": bool(natural), "bad_epochs": self.bad_epochs,
                    "local_best": self.best, "dev_loss_before": float(loss)}
        return None

    def inserted(self, epoch, post_loss):
        self.best, self.bad_epochs = float(post_loss), 0
        self.last_growth_epoch = epoch
        self.events += 1

    def state_dict(self):
        return asdict(self)


def learning_rate(epoch, tail_start, cfg):
    recipe = cfg["training"]
    if epoch <= recipe["warmup_epochs"]:
        fraction = (epoch - 1) / (recipe["warmup_epochs"] - 1)
        return recipe["warmup_start_lr"] + fraction * (recipe["lr"] - recipe["warmup_start_lr"])
    if tail_start is None or epoch <= tail_start:
        return recipe["lr"]
    index = epoch - tail_start - 1
    if not 0 <= index < recipe["tail_epochs"]:
        raise ValueError("Epoch outside the locked continuation horizon")
    fraction = index / (recipe["tail_epochs"] - 1)
    return recipe["tail_min_lr"] + 0.5 * (recipe["lr"] - recipe["tail_min_lr"]) * (1 + math.cos(math.pi * fraction))
