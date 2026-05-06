from datetime import datetime, timedelta
from config import ANTI_LOSS_ENABLED, MAX_CONSECUTIVE_LOSSES, PAUSE_AFTER_LOSS_MINUTES


class RiskManager:
    def __init__(self):
        self.consecutive_losses = 0
        self.paused_until: datetime | None = None

    def is_paused(self) -> bool:
        if not ANTI_LOSS_ENABLED:
            return False
        if self.paused_until and datetime.now() < self.paused_until:
            remaining = int((self.paused_until - datetime.now()).total_seconds() / 60)
            print(f"[risk] Signals paused. Resuming in ~{remaining} min.")
            return True
        if self.paused_until and datetime.now() >= self.paused_until:
            print("[risk] Pause lifted. Resuming signals.")
            self.paused_until = None
            self.consecutive_losses = 0
        return False

    def register_loss(self):
        if not ANTI_LOSS_ENABLED:
            return
        self.consecutive_losses += 1
        print(f"[risk] Consecutive losses: {self.consecutive_losses}")
        if self.consecutive_losses >= MAX_CONSECUTIVE_LOSSES:
            self.paused_until = datetime.now() + timedelta(minutes=PAUSE_AFTER_LOSS_MINUTES)
            print(f"[risk] Limit reached. Pausing until {self.paused_until.strftime('%H:%M')}")

    def register_win(self):
        self.consecutive_losses = 0
