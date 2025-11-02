# data/data_loader.py

from datetime import datetime, timedelta
import pandas as pd
from typing import Optional
from pydantic import BaseModel
from .breeze_connector import BreezeApiConnector
from utils.logger_config import get_logger


logger = get_logger(__name__)


class DataLoader(BaseModel):
    """Handles loading market data via Breeze API"""
    
    
    connector:BreezeApiConnector 
    
    def get_underlying_price(self, 
                            symbol: str, 
                            start_date: str, 
                            entry_time_str: str = "09:15:00") -> Optional[float]:
        """
        Get underlying price at specific time on a given date
        
        Parameters:
        -----------
        symbol: Stock symbol (NIFTY, BANKNIFTY, etc.)
        start_date: Date in YYYY-MM-DD format
        entry_time_str: Time in HH:MM:SS format
        
        Returns:
        --------
        float: Underlying price or None if not found
        """
        try:
            end_date = str((pd.to_datetime(start_date) + timedelta(days=1)).date())
            
            data = self.connector.get_historical_equity_data(
                interval="1minute",
                start_date=start_date,
                end_date=end_date,
                stock_code=symbol
            )
            logger.debug(f"Raw API data: {data}")
            if data is None or data.empty:
                logger.warning(f"⚠️ No underlying data for {symbol} on {start_date}")
                return None
            
            data["datetime"] = pd.to_datetime(data["datetime"]).dt.tz_localize(None)
            target_ts = pd.to_datetime(f"{start_date} {entry_time_str}")
            
            row = data[data["datetime"] >= target_ts]
            
            if row.empty:
                logger.warning(f"⚠️ No {entry_time_str} price for {symbol} on {start_date}")
                return None
            
            return float(row.iloc[0]["close"])
        
        except Exception as e:
            logger.exception(f"❌ Failed to get underlying price: {e}")
            return None
    
    def get_options_data(self,
                     interval: str,
                     start_date: str,
                     stock_code: str,
                     expiry_date: str,
                     right: str,
                     strike_price: int) -> Optional[pd.DataFrame]:
        """
        Get options data for specific strike
        
        Parameters:
        -----------
        interval: 1minute, 5minute, etc.
        start_date: Date in DD-MM-YYYY format (your convention)
        stock_code: NIFTY, CNXBAN, FINNIFTY
        expiry_date: Expiry date in DD-MM-YYYY format
        right: call or put
        strike_price: Strike price as integer
        
        Returns:
        --------
        DataFrame with options data
        """
        try:
            logger.info(
                f"Fetching options data | symbol={stock_code}, "
                f"strike={strike_price}, right={right.upper()}, "
                f"start={start_date}, expiry={expiry_date}, interval={interval}"
            )

            # Compute end_date (next day)
            end_date = str((pd.to_datetime(start_date, format="%Y-%m-%d") + timedelta(days=1)).date())

            logger.debug(f"Calculated end_date: {end_date}")

            # Fetch data
            df = self.connector.get_historical_options_data(
                interval=interval,
                start_date=start_date,
                end_date=end_date,
                stock_code=stock_code,
                expiry_date=expiry_date,
                right=right,
                strike_price=strike_price
            )

            # Handle response
            if df is None or df.empty:
                logger.warning(
                    f"No options data returned | {stock_code} {strike_price}{right.upper()} "
                    f"({start_date} → {end_date})"
                )
                return None

            logger.info(
                f"✅ Retrieved {len(df)} rows for {stock_code} {strike_price}{right.upper()} "
                f"({interval}, {start_date} → {end_date})"
            )
            return df

        except Exception as e:
            logger.exception(
                f"❌ Error fetching options data for {stock_code} {strike_price}{right.upper()}: {e}"
            )
            return None
        
    def get_vix_df(self, 
                            start_date: str,
                            symbol: str= 'INDVIX',  
                            entry_time_str: str = "09:15:00") -> Optional[pd.DataFrame]:
        
        try:
            
            end_date = str((pd.to_datetime(start_date) + timedelta(days=1)).date())
            logger.debug(f"Calculated end_date: {end_date}")
            vix_df = self.connector.get_historical_equity_data(
                interval="1minute",
                start_date=start_date,
                end_date=end_date,
                stock_code=symbol
            )
            logger.debug(f"Raw API data: {vix_df}")
            if vix_df is None or vix_df.empty:
                logger.warning(f"⚠️ No underlying data for {symbol} on {start_date}")
                return None
            vix_df['datetime'] = pd.to_datetime(vix_df['datetime'])
            vix_df.set_index(vix_df['datetime'],inplace=True)
            return vix_df
        
        except Exception as e:
            logger.exception(f"❌ Failed to get vix_df : {e}")
            return None
    