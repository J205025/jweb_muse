from sqlalchemy import Boolean, Column, Float, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    settings = Column(String)
    cash = Column(Float, default=1000000.0)

    playlists = relationship("UserPlaylist", back_populates="owner")
    favorite_stocks = relationship("FavoriteStock", back_populates="owner")
    observe_stocks = relationship("ObserveStock", back_populates="owner")
    grup8_stocks = relationship("Grup8Stock", back_populates="owner")
    grup1_stocks = relationship("Grup1Stock", back_populates="owner")
    grup2_stocks = relationship("Grup2Stock", back_populates="owner")
    grup3_stocks = relationship("Grup3Stock", back_populates="owner")
    grup4_stocks = relationship("Grup4Stock", back_populates="owner")
    grup5_stocks = relationship("Grup5Stock", back_populates="owner")
    grup6_stocks = relationship("Grup6Stock", back_populates="owner")
    grup7_stocks = relationship("Grup7Stock", back_populates="owner")
    grup10_stocks = relationship("Grup10Stock", back_populates="owner")
    grup11_stocks = relationship("Grup11Stock", back_populates="owner")
    grup9_stocks = relationship("Grup9Stock", back_populates="owner")
    stock_holdings = relationship("StockSimulationHolding", back_populates="owner")
    stock_history = relationship("StockSimulationHistory", back_populates="owner")
    stock_notes = relationship("StockNote", back_populates="owner")
    login_logs = relationship("UserLoginLog", back_populates="owner")

class UserLoginLog(Base):
    __tablename__ = "user_login_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    login_time = Column(String)
    ip_address = Column(String, nullable=True)

    owner = relationship("User", back_populates="login_logs")

class StockSimulationHolding(Base):
    __tablename__ = "stock_simulation_holdings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    stock_name = Column(String)
    buy_price = Column(Float)
    quantity = Column(Integer)
    buy_date = Column(String)
    buy_cost = Column(Float)

    owner = relationship("User", back_populates="stock_holdings")

class StockSimulationHistory(Base):
    __tablename__ = "stock_simulation_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    stock_name = Column(String)
    buy_price = Column(Float)
    sell_price = Column(Float)
    quantity = Column(Integer)
    profit_loss = Column(Float)
    buy_date = Column(String)
    sell_date = Column(String)

    owner = relationship("User", back_populates="stock_history")

class UserPlaylist(Base):
    __tablename__ = "user_playlists"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    playlist_name = Column(String, index=True) # e.g., "pc_playlist"
    playlist_data = Column(String) # Storing as a JSON string for simplicity

    owner = relationship("User", back_populates="playlists")
class TWStock(Base):
    __tablename__ = "tw_stocks"

    id = Column(Integer, primary_key=True, index=True)
    stock_code = Column(String, index=True)
    stock_name = Column(String, index=True)
    trade_date = Column(String, index=True)
    closing_price = Column(String)
    trade_volume = Column(Integer)
    trade_type = Column(String, default='up')
    trade_market = Column(String, default='TWSE')

class FavoriteStock(Base):
    __tablename__ = "favorite_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    purchase_price = Column(Float, default=0.0)
    purchase_quantity = Column(Integer, default=0)
    realtime_price = Column(Float, default=0.0)

    owner = relationship("User", back_populates="favorite_stocks")

class ObserveStock(Base):
    __tablename__ = "observe_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    observe_price = Column(Float, default=0.0)
    realtime_price = Column(Float, default=0.0)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

    owner = relationship("User", back_populates="observe_stocks")
    price_history = relationship("ObservePriceHistory", back_populates="observe_stock", cascade="all, delete-orphan")

class ObservePriceHistory(Base):
    __tablename__ = "observe_price_history"

    id = Column(Integer, primary_key=True, index=True)
    observe_stock_id = Column(Integer, ForeignKey("observe_stocks.id"))
    trade_date = Column(String, index=True)
    closing_price = Column(Float)
    highest_price = Column(Float)
    lowest_price = Column(Float)

    observe_stock = relationship("ObserveStock", back_populates="price_history")

class Grup8Stock(Base):
    __tablename__ = "grup8_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    observe_price = Column(Float, default=0.0)
    realtime_price = Column(Float, default=0.0)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

    owner = relationship("User", back_populates="grup8_stocks")
    price_history = relationship("Grup8PriceHistory", back_populates="grup8_stock", cascade="all, delete-orphan")

class Grup8PriceHistory(Base):
    __tablename__ = "grup8_price_history"

    id = Column(Integer, primary_key=True, index=True)
    grup8_stock_id = Column(Integer, ForeignKey("grup8_stocks.id"))
    trade_date = Column(String, index=True)
    closing_price = Column(Float)
    highest_price = Column(Float)
    lowest_price = Column(Float)

    grup8_stock = relationship("Grup8Stock", back_populates="price_history")

class Grup1Stock(Base):
    __tablename__ = "grup1_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    observe_price = Column(Float, default=0.0)
    realtime_price = Column(Float, default=0.0)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

    owner = relationship("User", back_populates="grup1_stocks")
    price_history = relationship("Grup1PriceHistory", back_populates="grup1_stock", cascade="all, delete-orphan")

class Grup1PriceHistory(Base):
    __tablename__ = "grup1_price_history"

    id = Column(Integer, primary_key=True, index=True)
    grup1_stock_id = Column(Integer, ForeignKey("grup1_stocks.id"))
    trade_date = Column(String, index=True)
    closing_price = Column(Float)
    highest_price = Column(Float)
    lowest_price = Column(Float)

    grup1_stock = relationship("Grup1Stock", back_populates="price_history")

class Grup2Stock(Base):
    __tablename__ = "grup2_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    observe_price = Column(Float, default=0.0)
    realtime_price = Column(Float, default=0.0)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

    owner = relationship("User", back_populates="grup2_stocks")
    price_history = relationship("Grup2PriceHistory", back_populates="grup2_stock", cascade="all, delete-orphan")

class Grup2PriceHistory(Base):
    __tablename__ = "grup2_price_history"

    id = Column(Integer, primary_key=True, index=True)
    grup2_stock_id = Column(Integer, ForeignKey("grup2_stocks.id"))
    trade_date = Column(String, index=True)
    closing_price = Column(Float)
    highest_price = Column(Float)
    lowest_price = Column(Float)

    grup2_stock = relationship("Grup2Stock", back_populates="price_history")

class Grup3Stock(Base):
    __tablename__ = "grup3_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    observe_price = Column(Float, default=0.0)
    realtime_price = Column(Float, default=0.0)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

    owner = relationship("User", back_populates="grup3_stocks")
    price_history = relationship("Grup3PriceHistory", back_populates="grup3_stock", cascade="all, delete-orphan")

class Grup3PriceHistory(Base):
    __tablename__ = "grup3_price_history"

    id = Column(Integer, primary_key=True, index=True)
    grup3_stock_id = Column(Integer, ForeignKey("grup3_stocks.id"))
    trade_date = Column(String, index=True)
    closing_price = Column(Float)
    highest_price = Column(Float)
    lowest_price = Column(Float)

    grup3_stock = relationship("Grup3Stock", back_populates="price_history")

class Grup4Stock(Base):
    __tablename__ = "grup4_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    observe_price = Column(Float, default=0.0)
    realtime_price = Column(Float, default=0.0)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

    owner = relationship("User", back_populates="grup4_stocks")
    price_history = relationship("Grup4PriceHistory", back_populates="grup4_stock", cascade="all, delete-orphan")

class Grup4PriceHistory(Base):
    __tablename__ = "grup4_price_history"

    id = Column(Integer, primary_key=True, index=True)
    grup4_stock_id = Column(Integer, ForeignKey("grup4_stocks.id"))
    trade_date = Column(String, index=True)
    closing_price = Column(Float)
    highest_price = Column(Float)
    lowest_price = Column(Float)

    grup4_stock = relationship("Grup4Stock", back_populates="price_history")

class Grup5Stock(Base):
    __tablename__ = "grup5_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    observe_price = Column(Float, default=0.0)
    realtime_price = Column(Float, default=0.0)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

    owner = relationship("User", back_populates="grup5_stocks")
    price_history = relationship("Grup5PriceHistory", back_populates="grup5_stock", cascade="all, delete-orphan")

class Grup5PriceHistory(Base):
    __tablename__ = "grup5_price_history"

    id = Column(Integer, primary_key=True, index=True)
    grup5_stock_id = Column(Integer, ForeignKey("grup5_stocks.id"))
    trade_date = Column(String, index=True)
    closing_price = Column(Float)
    highest_price = Column(Float)
    lowest_price = Column(Float)

    grup5_stock = relationship("Grup5Stock", back_populates="price_history")

class Grup6Stock(Base):
    __tablename__ = "grup6_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    observe_price = Column(Float, default=0.0)
    realtime_price = Column(Float, default=0.0)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

    owner = relationship("User", back_populates="grup6_stocks")
    price_history = relationship("Grup6PriceHistory", back_populates="grup6_stock", cascade="all, delete-orphan")

class Grup6PriceHistory(Base):
    __tablename__ = "grup6_price_history"

    id = Column(Integer, primary_key=True, index=True)
    grup6_stock_id = Column(Integer, ForeignKey("grup6_stocks.id"))
    trade_date = Column(String, index=True)
    closing_price = Column(Float)
    highest_price = Column(Float)
    lowest_price = Column(Float)

    grup6_stock = relationship("Grup6Stock", back_populates="price_history")

class Grup7Stock(Base):
    __tablename__ = "grup7_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    observe_price = Column(Float, default=0.0)
    realtime_price = Column(Float, default=0.0)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

    owner = relationship("User", back_populates="grup7_stocks")
    price_history = relationship("Grup7PriceHistory", back_populates="grup7_stock", cascade="all, delete-orphan")

class Grup7PriceHistory(Base):
    __tablename__ = "grup7_price_history"

    id = Column(Integer, primary_key=True, index=True)
    grup7_stock_id = Column(Integer, ForeignKey("grup7_stocks.id"))
    trade_date = Column(String, index=True)
    closing_price = Column(Float)
    highest_price = Column(Float)
    lowest_price = Column(Float)

    grup7_stock = relationship("Grup7Stock", back_populates="price_history")


class Grup10Stock(Base):
    __tablename__ = "grup10_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    observe_price = Column(Float, default=0.0)
    realtime_price = Column(Float, default=0.0)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

    owner = relationship("User", back_populates="grup10_stocks")
    price_history = relationship("Grup10PriceHistory", back_populates="grup10_stock", cascade="all, delete-orphan")

class Grup10PriceHistory(Base):
    __tablename__ = "grup10_price_history"

    id = Column(Integer, primary_key=True, index=True)
    grup10_stock_id = Column(Integer, ForeignKey("grup10_stocks.id"))
    trade_date = Column(String, index=True)
    closing_price = Column(Float)
    highest_price = Column(Float)
    lowest_price = Column(Float)

    grup10_stock = relationship("Grup10Stock", back_populates="price_history")


class Grup11Stock(Base):
    __tablename__ = "grup11_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    observe_price = Column(Float, default=0.0)
    realtime_price = Column(Float, default=0.0)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

    owner = relationship("User", back_populates="grup11_stocks")
    price_history = relationship("Grup11PriceHistory", back_populates="grup11_stock", cascade="all, delete-orphan")

class Grup11PriceHistory(Base):
    __tablename__ = "grup11_price_history"

    id = Column(Integer, primary_key=True, index=True)
    grup11_stock_id = Column(Integer, ForeignKey("grup11_stocks.id"))
    trade_date = Column(String, index=True)
    closing_price = Column(Float)

    grup11_stock = relationship("Grup11Stock", back_populates="price_history")

class Grup9Stock(Base):
    __tablename__ = "grup9_stocks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    observe_price = Column(Float, default=0.0)
    realtime_price = Column(Float, default=0.0)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

    owner = relationship("User", back_populates="grup9_stocks")
    price_history = relationship("Grup9PriceHistory", back_populates="grup9_stock", cascade="all, delete-orphan")

class Grup9PriceHistory(Base):
    __tablename__ = "grup9_price_history"

    id = Column(Integer, primary_key=True, index=True)
    grup9_stock_id = Column(Integer, ForeignKey("grup9_stocks.id"))
    trade_date = Column(String, index=True)
    closing_price = Column(Float)
    highest_price = Column(Float)
    lowest_price = Column(Float)

    grup9_stock = relationship("Grup9Stock", back_populates="price_history")

class StockNote(Base):
    __tablename__ = "stock_notes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    stock_code = Column(String, index=True)
    note = Column(String, default="")

    owner = relationship("User", back_populates="stock_notes")

class GlobalStockState(Base):
    __tablename__ = "global_stock_states"

    id = Column(Integer, primary_key=True, index=True)
    stock_code = Column(String, index=True, unique=True)
    update_date = Column(String)
    state1 = Column(String, default="")
    state2 = Column(String, default="")
    state3 = Column(String, default="")
    state4 = Column(String, default="")
    state5 = Column(String, default="")
    state6 = Column(String, default="")

class GlobalPriceHistory(Base):
    __tablename__ = "global_price_history"

    id = Column(Integer, primary_key=True, index=True)
    stock_code = Column(String, index=True)
    trade_date = Column(String, index=True)
    closing_price = Column(Float)
    highest_price = Column(Float)
    lowest_price = Column(Float)

class MarketHoliday(Base):
    __tablename__ = "market_holidays"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(String, unique=True, index=True) # YYYY-MM-DD
    name = Column(String, default="") # Holiday name

class StockTransactionData(Base):
    __tablename__ = "stock_transaction_data"

    id = Column(Integer, primary_key=True, index=True)
    stock_code = Column(String, index=True)
    trade_date = Column(String, index=True) # format YYYYMMDD
    open_price = Column(Float)
    close_price = Column(Float)
    high_price = Column(Float)
    low_price = Column(Float)
    volume = Column(Integer)


class UserCustomSector(Base):
    __tablename__ = "user_custom_sectors"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    name = Column(String, index=True)


class UserCustomSectorStock(Base):
    __tablename__ = "user_custom_sector_stocks"

    id = Column(Integer, primary_key=True, index=True)
    sector_id = Column(Integer, ForeignKey("user_custom_sectors.id", ondelete="CASCADE"), index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    stock_code = Column(String, index=True)
    realtime_price = Column(Float, nullable=True)


class CalendarMemo(Base):
    __tablename__ = "calendar_memos"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), index=True)
    memo_date = Column(String, index=True)  # YYYY-MM-DD
    title = Column(String, default="")
    content = Column(String, default="")
