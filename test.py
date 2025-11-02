from strategy_config.strategy_config import StrategyConfig
from data.breeze_connector import BreezeApiConnector
from breeze_connect import BreezeConnect
from data.data_loader import DataLoader
from strategy.vix_entry_manager import VIXSignalEntryManager


from datetime import datetime, timedelta
import pandas as pd
from pydantic import BaseModel
from utils.logger_config import get_logger

logger = get_logger(__name__)

class BacktestEngine:
    """Main backtesting engine for straddle strategy"""
    
    def __init__(self, config: StrategyConfig):
        self.config = config
        
        # Initialize components
        self.connector = BreezeApiConnector(api_key=config.api_key,api_secret=config.api_secret,session_token=config.session_token)
        self.connector.authenticate()
        
        self.data_loader = DataLoader(connector=self.connector)
        self.strategy = StraddleStrategy(config)
        
        self.results = []
        self.minute_pnl_records = {}
        
        # Create output directory for CSV files
        self.output_dir = "backtest_results"
        os.makedirs(self.output_dir, exist_ok=True)
    












'''
breeze = BreezeConnect(strategy_config.api_key)

breeze.generate_session(strategy_config.api_secret,strategy_config.session_token)

print(breeze.get_historical_data_v2(
    interval="1minute",
    from_date="2025-10-28T00:00:00.000Z",
    to_date="2025-10-29T00:00:00.000Z",
    stock_code="INDVIX",
    exchange_code="NSE",
    product_type="cash"
))








nifty_data = breeze.get_historical_equity_data(
    interval='1minute',
    start_date='2025-10-28',
    end_date='2025-10-29',
    stock_code='INDVIX',
)



nifty_options_data = breeze.get_historical_options_data(
    interval='1minute',
    start_date='2025-10-28',
    end_date='2025-10-29',
    stock_code='NIFTY',
    expiry_date='2025-10-28',
    right='call',
    strike_price=25400,
)'''

