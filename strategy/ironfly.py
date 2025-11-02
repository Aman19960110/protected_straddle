import pandas as pd
from datetime import timedelta
from typing import Tuple
from utils.logger_config import get_logger

logger = get_logger(__name__)

class StraddleStrategy:
    """
    Short Straddle Strategy Implementation with Stop Loss (SL),
    Take Profit (TP), slippage, and trading costs.
    """

    def __init__(self, config):
        self.config = config

        self.entry_time = getattr(config, "entry_time", "09:15")
        self.exit_time = getattr(config, "exit_time", "15:20")
        self.lot_size = getattr(config, "lot_size", 50)
        self.stop_loss_pct = getattr(config, "stop_loss_pct", 30)
        self.take_profit_pct = getattr(config, "target_profit_pct", None)
        self.per_leg = getattr(config, "per_leg", True)
        self.index = getattr(config, "index", "NIFTY")
        self.lot_multiplier = getattr(config, "lot_multiplier", 1)
        self.commission_per_lot = getattr(config, "commission_per_lot", 0.0)
        self.slippage_points = getattr(config, "slippage_points", 0.0)

        logger.info(
            f"Initialized StraddleStrategy for {self.index} | "
            f"SL={self.stop_loss_pct}%, TP={self.take_profit_pct}%, "
            f"Lot={self.lot_size}, PerLeg={self.per_leg}"
        )

    # ---------------------------------------------------------------------
    # ATM Strike Calculation
    # ---------------------------------------------------------------------
    def calculate_atm_strike(self, underlying_price: float) -> int:
        strike_intervals = {
            'NIFTY': 50,
            'BANKNIFTY': 100,
            'FINNIFTY': 50,
            'MIDCPNIFTY': 25
        }
        steps = strike_intervals.get(self.index.upper(), 50)
        remainder = underlying_price % steps
        atm_strike = int(underlying_price - remainder + (steps if remainder >= steps / 2 else 0))
        logger.debug(f"ATM Strike for {self.index} @ Spot {underlying_price}: {atm_strike}")
        return atm_strike