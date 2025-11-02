from pydantic import BaseModel
from typing import Optional
import yaml
import os



class StrategyConfig(BaseModel):
    # Breeze API Credentials
    api_key:str 
    api_secret:str 
    session_token:int 

    # Strategy Settings
    index: str
      
    exit_time: str

    # Straddle Settings
    
    lot_size: int
    lot_multiplier: int

    #wings/hedge settings
    hedge_pct: int

    # Risk Management
    stop_loss_pct: int
    target_profit_pct: int
    max_loss_per_day: int
    

    # Re-entry Settings
    max_reentries: int
    reentry_delay_minutes: int





    # Trading Costs
    sell_leg_commision: float
    buy_leg_commidion: float
    slippage_points: float    



    @classmethod
    def from_yaml(cls,filepath:Optional[str]=None):
        if filepath is None:
            filepath = os.path.join(os.path.dirname(__file__),'credentials.yml')
        
        with open(filepath,'r') as file:
            config_dict = yaml.safe_load(file)

        return cls(**config_dict)