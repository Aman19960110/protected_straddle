from pydantic import BaseModel, Field, ConfigDict
from typing import cast
import pandas as pd
from datetime import timedelta
from utils.logger_config import get_logger

logger = get_logger(__name__)

class VIXSignalEntryManager(BaseModel):
    vix_df: pd.DataFrame
    reentry_delay: timedelta = Field(default=timedelta(minutes=15))
    last_exit_time: pd.Timestamp | None = None
    position_open: bool = False

    model_config = ConfigDict(arbitrary_types_allowed=True)

    def model_post_init(self, __context):
        """
        Called automatically after the model is created.
        """
        self.vix_df = self.vix_df.copy()
        if "ema_5" not in self.vix_df.columns:
            self.vix_df["ema_5"] = self.vix_df["close"].ewm(span=5, adjust=False).mean()
        logger.info("✅ EMA(5) calculated for India VIX dataframe.")

    # === Utility methods ===
    def _check_vix_condition(self, ts: pd.Timestamp) -> bool:
        if ts not in self.vix_df.index:
            return False
        vix_close:float = cast(float,self.vix_df.at[ts, "close"])
        vix_ema_5:float = cast(float, self.vix_df.at[ts, "ema_5"])
        condition = vix_close < vix_ema_5
        logger.debug(f"VIX check @ {ts}: {vix_close:.2f} < EMA5 {vix_ema_5:.2f} ? {condition}")
        return condition

    def _can_reenter(self, ts: pd.Timestamp) -> bool:
        if self.last_exit_time is None:
            return True
        return ts - self.last_exit_time >= self.reentry_delay

    def should_enter(self, ts: pd.Timestamp) -> bool:
        return (not self.position_open) and self._can_reenter(ts) and self._check_vix_condition(ts)

    def mark_entry(self, ts: pd.Timestamp):
        self.position_open = True
        logger.info(f"📈 Entered position at {ts}")

    def mark_exit(self, ts: pd.Timestamp):
        self.position_open = False
        self.last_exit_time = ts
        logger.info(f"📉 Exited position at {ts}, cooldown until {(ts + self.reentry_delay).time()}")
