from breeze_connect import BreezeConnect
from pydantic import BaseModel, ConfigDict
import pandas as pd
from typing import Optional, Dict
from utils.logger_config import get_logger
from datetime import datetime

logger = get_logger(__name__)  

class BreezeApiConnector(BaseModel):
    api_key:str 
    api_secret:str
    session_token:int
    breeze: Optional[BreezeConnect] | None = None  

    model_config = ConfigDict(arbitrary_types_allowed=True)

    

    def authenticate(self) -> bool:
        try:
            self.breeze = BreezeConnect(api_key=self.api_key)

            # Generate Session
            self.breeze.generate_session(api_secret=self.api_secret,
                        session_token=self.session_token)

            logger.info("✅ Breeze API connected successfully.")
            return True
        except Exception as e:
            logger.exception(f"❌ Connection failed: {e}")
            return False
   
    def _normalize_api_response_to_df(self, data):
        logger.debug(f"Raw API data: {data}")
        if data is None:
            logger.warning("Received None data in _normalize_api_response_to_df.")
            return None

        payload = data.get("Success", data) if isinstance(data, dict) else data
        logger.debug(f"Extracted payload: {payload}")
        try:
            # Wrap single-record dicts in a list
            if isinstance(payload, dict):
                if all(not isinstance(v, (list, dict)) for v in payload.values()):
                    payload = [payload]

            df = pd.DataFrame(payload)
            logger.info(f"Normalized API response to DataFrame with shape {df.shape}")

            if df.empty:
                logger.warning("Normalized DataFrame is empty.")
                return None

            # Convert datetime column
            dt_candidates = [c for c in df.columns if c.lower() in ("datetime", "date", "time", "timestamp")]
            if dt_candidates:
                df["datetime"] = pd.to_datetime(df[dt_candidates[0]], errors="coerce")

            # Add close column if missing
            if "close" not in df.columns:
                alt_close = next((c for c in df.columns if c.lower() in ("closeprice", "last", "ltp", "lastprice")), None)
                if alt_close:
                    df["close"] = pd.to_numeric(df[alt_close], errors="coerce")

            return df

        except Exception as e:
            logger.exception(f"Error normalizing API response: {e}")
            return None


    def get_historical_options_data(self,
                                   interval: str,
                                   start_date: str,
                                   end_date: str,
                                   stock_code: str,
                                   expiry_date: str,
                                   right: str,
                                   strike_price: int,
                                   **kwargs) -> Optional[pd.DataFrame]:
        """
        Fetch historical options data from Breeze API
        
        Parameters:
        -----------
        interval: 1minute, 5minute, 30minute, 1day
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        stock_code: NIFTY, CNXBAN, FINNIFTY
        expiry_date: Expiry date (YYYY-MM-DD)
        right: call or put
        strike_price: Strike price as integer
        
        Returns:
        --------
        DataFrame with historical options data
        """
        try:
            params = dict(interval=interval, start_date=start_date, end_date=end_date, stock_code=stock_code,expiry_date=expiry_date,right=right,strike_price=strike_price)
            params.update(kwargs)
            logger.info(f"Requesting historical options data with params: {params}")
            data = self.breeze.get_historical_data_v2(
                interval=interval,
                from_date=f"{start_date}T09:15:00.000Z",
                to_date=f"{end_date}T15:30:00.000Z",
                stock_code=stock_code,
                exchange_code="NFO",
                product_type="options",
                expiry_date=f"{expiry_date}T15:30:00.000Z",
                right=right,
                strike_price=str(strike_price),
            )
            logger.debug(f"Raw API response: {data}")
            df = self._normalize_api_response_to_df(data)
            
            if df is None or "datetime" not in df.columns:
                logger.warning("❌ Error fetching option data: invalid response")
                return None
            
            return df.sort_values("datetime").reset_index(drop=True)
        
        except Exception as e:
            logger.exception(f"❌ Error fetching historical options data: {e}")
            return None
        
    def get_historical_equity_data(self,
                                   interval: str,
                                   start_date: str,
                                   end_date: str,
                                   stock_code: str,
                                   **kwargs) -> Optional[pd.DataFrame]:
        """
        Fetch historical equity/index data from Breeze API
        
        Parameters:
        -----------
        interval: 1minute, 5minute, 30minute, 1day
        start_date: Start date (YYYY-MM-DD)
        end_date: End date (YYYY-MM-DD)
        stock_code: NIFTY, CNXBAN, FINNIFTY
        
        Returns:
        --------
        DataFrame with historical equity data
        """
        try:
            params = dict(interval=interval, start_date=start_date, end_date=end_date, stock_code=stock_code)
            params.update(kwargs)
            logger.info(f"Requesting historical data with params: {params}")
            data = self.breeze.get_historical_data_v2(
                interval=interval,
                from_date=f"{start_date}T09:15:00.000Z",
                to_date=f"{end_date}T15:30:00.000Z",
                stock_code=stock_code,
                exchange_code="NSE",
                product_type="cash",
            )
            logger.debug(f"Raw API response: {data}")
            df = self._normalize_api_response_to_df(data)
            
            if df is None or "datetime" not in df.columns:
                logger.warning("❌ Error fetching equity data: invalid response")
                return None
            
            return df.sort_values("datetime").reset_index(drop=True)
        
        except Exception as e:
            logger.exception(f"❌ Error fetching equity data: {e}")
            return None
        
    