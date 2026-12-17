from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class Settings(BaseModel):
    show_lyrics: bool
    show_radio_card: bool
    sleeping_time: int
    spare_setting1: bool
    spare_setting2: bool
    id3tagDisplaytype: bool = False

class UserCreate(BaseModel):
    username: str
    password: str
    code: str

class UserResponse(BaseModel):
    id: int
    username: str
    settings: Optional[Settings]
    cash: float
    is_admin: bool = False

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    username: str
    password: str

class UserPasswordChange(BaseModel):
    current_password: str
    new_password: str

class Token(BaseModel):
    access_token: str
    token_type: str

class PlaylistPayload(BaseModel):
    songs: List[str]

class PlaylistsListResponse(BaseModel):
    names: List[str]

class UserPlaylistBase(BaseModel):
    playlist_name: str
    playlist_data: str

class UserPlaylistCreate(UserPlaylistBase):
    pass

class UserPlaylistResponse(UserPlaylistBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

class SongRequest(BaseModel):
    path: str

class TWStockBase(BaseModel):
    stock_code: str
    stock_name: str
    trade_date: str
    closing_price: str
    trade_volume: int
    trade_type: str
    trade_market: str

class TWStock(TWStockBase):
    id: int

    class Config:
        from_attributes = True

class FavoriteStockBase(BaseModel):
    stock_code: str

class FavoriteStockCreate(FavoriteStockBase):
    pass

class FavoriteStock(FavoriteStockBase):
    id: int
    user_id: int
    purchase_price: Optional[float] = 0.0
    purchase_quantity: Optional[int] = 0
    realtime_price: Optional[float] = 0.0

    class Config:
        from_attributes = True

class FavoriteStockUpdate(BaseModel):
    purchase_price: Optional[float] = None
    purchase_quantity: Optional[int] = None
    realtime_price: Optional[float] = None

class ObserveStockBase(BaseModel):
    stock_code: str

class ObserveStockCreate(ObserveStockBase):
    pass

class ObservePriceHistory(BaseModel):
    id: int
    observe_stock_id: int
    trade_date: str
    closing_price: float

    class Config:
        from_attributes = True

class ObserveStock(ObserveStockBase):
    id: int
    user_id: int
    observe_price: Optional[float] = 0.0
    realtime_price: Optional[float] = 0.0
    state1: Optional[str] = ""
    state2: Optional[str] = ""
    state3: Optional[str] = ""
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
    price_history: List[ObservePriceHistory] = []

    class Config:
        from_attributes = True

class ObserveStockUpdate(BaseModel):
    observe_price: Optional[float] = None
    realtime_price: Optional[float] = None
    state1: Optional[str] = None
    state2: Optional[str] = None
    state3: Optional[str] = None
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""

class Grup8StockBase(BaseModel):
    stock_code: str

class Grup8StockCreate(Grup8StockBase):
    pass

class Grup8PriceHistory(BaseModel):
    id: int
    grup8_stock_id: int
    trade_date: str
    closing_price: float

    class Config:
        from_attributes = True

class Grup8Stock(Grup8StockBase):
    id: int
    user_id: int
    observe_price: Optional[float] = 0.0
    realtime_price: Optional[float] = 0.0
    state1: Optional[str] = ""
    state2: Optional[str] = ""
    state3: Optional[str] = ""
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
    price_history: List[Grup8PriceHistory] = []

    class Config:
        from_attributes = True

class Grup8StockUpdate(BaseModel):
    observe_price: Optional[float] = None
    realtime_price: Optional[float] = None
    state1: Optional[str] = None
    state2: Optional[str] = None
    state3: Optional[str] = None
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""

class Grup1StockBase(BaseModel):
    stock_code: str

class Grup1StockCreate(Grup1StockBase):
    pass

class Grup1PriceHistory(BaseModel):
    id: int
    grup1_stock_id: int
    trade_date: str
    closing_price: float

    class Config:
        from_attributes = True

class Grup1Stock(Grup1StockBase):
    id: int
    user_id: int
    observe_price: Optional[float] = 0.0
    realtime_price: Optional[float] = 0.0
    state1: Optional[str] = ""
    state2: Optional[str] = ""
    state3: Optional[str] = ""
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
    price_history: List[Grup1PriceHistory] = []

    class Config:
        from_attributes = True

class Grup1StockUpdate(BaseModel):
    observe_price: Optional[float] = None
    realtime_price: Optional[float] = None
    state1: Optional[str] = None
    state2: Optional[str] = None
    state3: Optional[str] = None
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""

class Grup2StockBase(BaseModel):
    stock_code: str

class Grup2StockCreate(Grup2StockBase):
    pass

class Grup2PriceHistory(BaseModel):
    id: int
    grup2_stock_id: int
    trade_date: str
    closing_price: float

    class Config:
        from_attributes = True

class Grup2Stock(Grup2StockBase):
    id: int
    user_id: int
    observe_price: Optional[float] = 0.0
    realtime_price: Optional[float] = 0.0
    state1: Optional[str] = ""
    state2: Optional[str] = ""
    state3: Optional[str] = ""
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
    price_history: List[Grup2PriceHistory] = []

    class Config:
        from_attributes = True

class Grup2StockUpdate(BaseModel):
    observe_price: Optional[float] = None
    realtime_price: Optional[float] = None
    state1: Optional[str] = None
    state2: Optional[str] = None
    state3: Optional[str] = None
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""

class Grup3StockBase(BaseModel):
    stock_code: str

class Grup3StockCreate(Grup3StockBase):
    pass

class Grup3PriceHistory(BaseModel):
    id: int
    grup3_stock_id: int
    trade_date: str
    closing_price: float

    class Config:
        from_attributes = True

class Grup3Stock(Grup3StockBase):
    id: int
    user_id: int
    observe_price: Optional[float] = 0.0
    realtime_price: Optional[float] = 0.0
    state1: Optional[str] = ""
    state2: Optional[str] = ""
    state3: Optional[str] = ""
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
    price_history: List[Grup3PriceHistory] = []

    class Config:
        from_attributes = True

class Grup3StockUpdate(BaseModel):
    observe_price: Optional[float] = None
    realtime_price: Optional[float] = None
    state1: Optional[str] = None
    state2: Optional[str] = None
    state3: Optional[str] = None
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""

class Grup4StockBase(BaseModel):
    stock_code: str

class Grup4StockCreate(Grup4StockBase):
    pass

class Grup4PriceHistory(BaseModel):
    id: int
    grup4_stock_id: int
    trade_date: str
    closing_price: float

    class Config:
        from_attributes = True

class Grup4Stock(Grup4StockBase):
    id: int
    user_id: int
    observe_price: Optional[float] = 0.0
    realtime_price: Optional[float] = 0.0
    state1: Optional[str] = ""
    state2: Optional[str] = ""
    state3: Optional[str] = ""
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
    price_history: List[Grup4PriceHistory] = []

    class Config:
        from_attributes = True

class Grup4StockUpdate(BaseModel):
    observe_price: Optional[float] = None
    realtime_price: Optional[float] = None
    state1: Optional[str] = None
    state2: Optional[str] = None
    state3: Optional[str] = None
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""

class Grup5StockBase(BaseModel):
    stock_code: str

class Grup5StockCreate(Grup5StockBase):
    pass

class Grup5PriceHistory(BaseModel):
    id: int
    grup5_stock_id: int
    trade_date: str
    closing_price: float

    class Config:
        from_attributes = True

class Grup5Stock(Grup5StockBase):
    id: int
    user_id: int
    observe_price: Optional[float] = 0.0
    realtime_price: Optional[float] = 0.0
    state1: Optional[str] = ""
    state2: Optional[str] = ""
    state3: Optional[str] = ""
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
    price_history: List[Grup5PriceHistory] = []

    class Config:
        from_attributes = True

class Grup5StockUpdate(BaseModel):
    observe_price: Optional[float] = None
    realtime_price: Optional[float] = None
    state1: Optional[str] = None
    state2: Optional[str] = None
    state3: Optional[str] = None
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""

class Grup6StockBase(BaseModel):
    stock_code: str

class Grup6StockCreate(Grup6StockBase):
    pass

class Grup6PriceHistory(BaseModel):
    id: int
    grup6_stock_id: int
    trade_date: str
    closing_price: float

    class Config:
        from_attributes = True

class Grup6Stock(Grup6StockBase):
    id: int
    user_id: int
    observe_price: Optional[float] = 0.0
    realtime_price: Optional[float] = 0.0
    state1: Optional[str] = ""
    state2: Optional[str] = ""
    state3: Optional[str] = ""
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
    price_history: List[Grup6PriceHistory] = []

    class Config:
        from_attributes = True

class Grup6StockUpdate(BaseModel):
    observe_price: Optional[float] = None
    realtime_price: Optional[float] = None
    state1: Optional[str] = None
    state2: Optional[str] = None
    state3: Optional[str] = None
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""

class Grup7StockBase(BaseModel):
    stock_code: str

class Grup7StockCreate(Grup7StockBase):
    pass

class Grup7PriceHistory(BaseModel):
    id: int
    grup7_stock_id: int
    trade_date: str
    closing_price: float

    class Config:
        from_attributes = True

class Grup7Stock(Grup7StockBase):
    id: int
    user_id: int
    observe_price: Optional[float] = 0.0
    realtime_price: Optional[float] = 0.0
    state1: Optional[str] = ""
    state2: Optional[str] = ""
    state3: Optional[str] = ""
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
    price_history: List[Grup7PriceHistory] = []

    class Config:
        from_attributes = True

class Grup7StockUpdate(BaseModel):
    observe_price: Optional[float] = None
    realtime_price: Optional[float] = None
    state1: Optional[str] = None
    state2: Optional[str] = None
    state3: Optional[str] = None
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""


class Grup10StockBase(BaseModel):
    stock_code: str

class Grup10StockCreate(Grup10StockBase):
    pass

class Grup10PriceHistory(BaseModel):
    id: int
    grup10_stock_id: int
    trade_date: str
    closing_price: float

    class Config:
        from_attributes = True

class Grup10Stock(Grup10StockBase):
    id: int
    user_id: int
    observe_price: Optional[float] = 0.0
    realtime_price: Optional[float] = 0.0
    state1: Optional[str] = ""
    state2: Optional[str] = ""
    state3: Optional[str] = ""
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
    price_history: List[Grup10PriceHistory] = []

    class Config:
        from_attributes = True

class Grup10StockUpdate(BaseModel):
    observe_price: Optional[float] = None
    realtime_price: Optional[float] = None
    state1: Optional[str] = None
    state2: Optional[str] = None
    state3: Optional[str] = None
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""


class Grup11StockBase(BaseModel):
    stock_code: str

class Grup11StockCreate(Grup11StockBase):
    pass

class Grup11PriceHistory(BaseModel):
    id: int
    grup11_stock_id: int
    trade_date: str
    closing_price: float

    class Config:
        from_attributes = True

class Grup11Stock(Grup11StockBase):
    id: int
    user_id: int
    observe_price: Optional[float] = 0.0
    realtime_price: Optional[float] = 0.0
    state1: Optional[str] = ""
    state2: Optional[str] = ""
    state3: Optional[str] = ""
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
    price_history: List[Grup11PriceHistory] = []

    class Config:
        from_attributes = True

class Grup11StockUpdate(BaseModel):
    observe_price: Optional[float] = None
    realtime_price: Optional[float] = None
    state1: Optional[str] = None
    state2: Optional[str] = None
    state3: Optional[str] = None
    state4: Optional[str] = None
    state5: Optional[str] = None
    state6: Optional[str] = None

class Grup9StockBase(BaseModel):
    stock_code: str

class Grup9StockCreate(Grup9StockBase):
    pass

class Grup9PriceHistory(BaseModel):
    id: int
    grup9_stock_id: int
    trade_date: str
    closing_price: float

    class Config:
        from_attributes = True

class Grup9Stock(Grup9StockBase):
    id: int
    user_id: int
    observe_price: Optional[float] = 0.0
    realtime_price: Optional[float] = 0.0
    state1: Optional[str] = ""
    state2: Optional[str] = ""
    state3: Optional[str] = ""
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
    price_history: List[Grup9PriceHistory] = []

    class Config:
        from_attributes = True

class Grup9StockUpdate(BaseModel):
    observe_price: Optional[float] = None
    realtime_price: Optional[float] = None
    state1: Optional[str] = None
    state2: Optional[str] = None
    state3: Optional[str] = None
    state4: Optional[str] = ""
    state5: Optional[str] = ""
    state6: Optional[str] = ""
# Schemas for Stock Simulation
class StockSimulationHoldingBase(BaseModel):
    stock_code: str
    stock_name: str
    buy_price: float
    quantity: int
    buy_date: date
    buy_cost: float

class StockSimulationHoldingCreate(StockSimulationHoldingBase):
    pass

class StockSimulationHolding(StockSimulationHoldingBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

class StockSimulationHistoryBase(BaseModel):
    stock_code: str
    stock_name: str
    buy_price: float
    sell_price: float
    quantity: int
    profit_loss: float
    buy_date: date
    sell_date: date

class StockSimulationHistoryCreate(StockSimulationHistoryBase):
    pass

class StockSimulationHistory(StockSimulationHistoryBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

class StockSimBuy(BaseModel):
    stock_code: str
    buy_price: float
    quantity: int

class StockSimSell(BaseModel):
    holding_id: int
    sell_price: float
    quantity: int

class User(UserResponse):
    is_active: bool
    stock_holdings: List[StockSimulationHolding] = []
    stock_history: List[StockSimulationHistory] = []
    stock_notes: List["StockNote"] = []
    observe_stocks: List[ObserveStock] = []
    grup8_stocks: List[Grup8Stock] = []
    grup1_stocks: List[Grup1Stock] = []
    grup2_stocks: List[Grup2Stock] = []
    grup3_stocks: List[Grup3Stock] = []
    grup4_stocks: List[Grup4Stock] = []
    grup5_stocks: List[Grup5Stock] = []
    grup6_stocks: List[Grup6Stock] = []
    grup7_stocks: List[Grup7Stock] = []
    grup10_stocks: List["Grup10Stock"] = []
    grup11_stocks: List["Grup11Stock"] = []
    grup9_stocks: List[Grup9Stock] = []

    class Config:
        from_attributes = True

class StockNoteBase(BaseModel):
    stock_code: str
    note: str

class StockNoteCreate(StockNoteBase):
    pass

class StockNoteUpdate(BaseModel):
    note: str

class StockNote(StockNoteBase):
    id: int
    user_id: int

    class Config:
        from_attributes = True

User.model_rebuild()
