import os, json, asyncio, httpx
from datetime import datetime
from fastapi import HTTPException, Depends, BackgroundTasks, UploadFile, File
from fastapi.responses import PlainTextResponse
from typing import List, Optional
from sqlalchemy.orm import Session
from pathlib import Path
from my_package.models import (
    User,
    TWStock,
    FavoriteStock,
    ObserveStock,
    Grup8Stock,
    Grup1Stock,
    Grup2Stock,
    Grup3Stock,
    Grup4Stock,
    Grup5Stock,
    Grup6Stock,
    Grup7Stock,
    Grup10Stock,
    Grup11Stock,
    Grup9Stock,
    StockSimulationHolding,
    StockSimulationHistory,
    StockNote,
    StockTransactionData,
    MarketHoliday,
    UserCustomSector,
    UserCustomSectorStock,
    CalendarMemo,
)
from my_package.schemas import (
    TWStock as TWStockSchema,
    FavoriteStock as FavoriteStockSchema,
    FavoriteStockCreate,
    FavoriteStockUpdate,
    ObserveStock as ObserveStockSchema,
    ObserveStockCreate,
    ObserveStockUpdate,
    Grup1Stock as Grup1StockSchema,
    Grup1StockCreate,
    Grup1StockUpdate,
    Grup2Stock as Grup2StockSchema,
    Grup2StockCreate,
    Grup2StockUpdate,
    Grup3Stock as Grup3StockSchema,
    Grup3StockCreate,
    Grup3StockUpdate,
    Grup4Stock as Grup4StockSchema,
    Grup4StockCreate,
    Grup4StockUpdate,
    Grup5Stock as Grup5StockSchema,
    Grup5StockCreate,
    Grup5StockUpdate,
    Grup6Stock as Grup6StockSchema,
    Grup6StockCreate,
    Grup6StockUpdate,
    Grup7Stock as Grup7StockSchema,
    Grup7StockCreate,
    Grup7StockUpdate,
    Grup8Stock as Grup8StockSchema,
    Grup8StockCreate,
    Grup8StockUpdate,
    Grup9Stock as Grup9StockSchema,
    Grup9StockCreate,
    Grup9StockUpdate,
    Grup10Stock as Grup10StockSchema,
    Grup10StockCreate,
    Grup10StockUpdate,
    Grup11Stock as Grup11StockSchema,
    Grup11StockCreate,
    Grup11StockUpdate,
    StockSimulationHolding as StockSimulationHoldingSchema,
    StockSimulationHistory as StockSimulationHistorySchema,
    StockSimBuy,
    StockSimSell,
    User as UserSchema,
    StockNote as StockNoteSchema,
    StockNoteCreate,
)
from my_package.auth import get_current_user
from my_package.database import get_db, SessionLocal
from twstockobvstate_task import update_observe_stocks
from fastapi import APIRouter
from my_package.globals import *

router = APIRouter()

@router.post("/users/me/favorites", response_model=FavoriteStockSchema)
def add_favorite_stock(
    favorite: FavoriteStockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_favorite = (
        db.query(FavoriteStock)
        .filter(
            FavoriteStock.user_id == current_user.id,
            FavoriteStock.stock_code == favorite.stock_code,
        )
        .first()
    )
    if db_favorite:
        raise HTTPException(status_code=400, detail="Stock already in favorites")

    db_favorite = FavoriteStock(user_id=current_user.id, stock_code=favorite.stock_code)
    db.add(db_favorite)
    db.commit()
    db.refresh(db_favorite)
    return db_favorite

@router.get("/users/me/favorites", response_model=List[FavoriteStockSchema])
def get_favorite_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    return (
        db.query(FavoriteStock).filter(FavoriteStock.user_id == current_user.id).all()
    )

@router.delete("/users/me/favorites/{stock_code}")
def delete_favorite_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_favorite = (
        db.query(FavoriteStock)
        .filter(
            FavoriteStock.user_id == current_user.id,
            FavoriteStock.stock_code == stock_code,
        )
        .first()
    )
    if not db_favorite:
        raise HTTPException(status_code=404, detail="Favorite stock not found")

    db.delete(db_favorite)
    db.commit()
    return {"message": "Favorite stock deleted successfully"}

@router.get("/users/me/stock_notes", response_model=List[StockNoteSchema])
def get_stock_notes(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    return db.query(StockNote).filter(StockNote.user_id == current_user.id).all()

@router.post("/users/me/stock_notes", response_model=StockNoteSchema)
def save_stock_note(
    note_in: StockNoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_note = (
        db.query(StockNote)
        .filter(
            StockNote.user_id == current_user.id,
            StockNote.stock_code == note_in.stock_code,
        )
        .first()
    )
    if db_note:
        db_note.note = note_in.note
    else:
        db_note = StockNote(
            user_id=current_user.id, stock_code=note_in.stock_code, note=note_in.note
        )
        db.add(db_note)
    db.commit()
    db.refresh(db_note)
    return db_note

@router.put("/users/me/favorites/{stock_code}", response_model=FavoriteStockSchema)
def update_favorite_stock(
    stock_code: str,
    favorite_data: FavoriteStockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_favorite = (
        db.query(FavoriteStock)
        .filter(
            FavoriteStock.user_id == current_user.id,
            FavoriteStock.stock_code == stock_code,
        )
        .first()
    )
    if not db_favorite:
        raise HTTPException(status_code=404, detail="Favorite stock not found")

    update_data = favorite_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_favorite, key, value)

    db.commit()
    db.refresh(db_favorite)
    return db_favorite

@router.post("/users/me/observe", response_model=ObserveStockSchema)
def add_observe_stock(
    observe: ObserveStockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_observe = (
        db.query(ObserveStock)
        .filter(
            ObserveStock.user_id == current_user.id,
            ObserveStock.stock_code == observe.stock_code,
        )
        .first()
    )
    if db_observe:
        raise HTTPException(status_code=400, detail="Stock already in observe list")

    db_observe = ObserveStock(user_id=current_user.id, stock_code=observe.stock_code)
    db.add(db_observe)
    db.commit()
    db.refresh(db_observe)
    return db_observe

@router.get("/users/me/observe", response_model=List[ObserveStockSchema])
def get_observe_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    stocks = (
        db.query(ObserveStock).filter(ObserveStock.user_id == current_user.id).all()
    )
    sync_global_states_to_list(db, stocks, datetime.now().strftime("%Y-%m-%d"))
    return stocks

@router.delete("/users/me/observe/{stock_code}")
def delete_observe_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_observe = (
        db.query(ObserveStock)
        .filter(
            ObserveStock.user_id == current_user.id,
            ObserveStock.stock_code == stock_code,
        )
        .first()
    )
    if not db_observe:
        raise HTTPException(status_code=404, detail="Observe stock not found")

    db.delete(db_observe)
    db.commit()
    return {"message": "Observe stock deleted successfully"}

@router.put("/users/me/observe/{stock_code}", response_model=ObserveStockSchema)
def update_observe_stock(
    stock_code: str,
    observe_data: ObserveStockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_observe = (
        db.query(ObserveStock)
        .filter(
            ObserveStock.user_id == current_user.id,
            ObserveStock.stock_code == stock_code,
        )
        .first()
    )
    if not db_observe:
        raise HTTPException(status_code=404, detail="Observe stock not found")

    update_data = observe_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_observe, key, value)

    db.commit()
    db.refresh(db_observe)
    return db_observe

@router.post("/users/me/grup8", response_model=Grup8StockSchema)
def add_grup8_stock(
    grup8: Grup8StockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup8 = (
        db.query(Grup8Stock)
        .filter(
            Grup8Stock.user_id == current_user.id,
            Grup8Stock.stock_code == grup8.stock_code,
        )
        .first()
    )
    if db_grup8:
        raise HTTPException(status_code=400, detail="Stock already in grup8 list")

    db_grup8 = Grup8Stock(user_id=current_user.id, stock_code=grup8.stock_code)
    db.add(db_grup8)
    db.commit()
    db.refresh(db_grup8)
    return db_grup8

@router.get("/users/me/grup8", response_model=List[Grup8StockSchema])
def get_grup8_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    stocks = db.query(Grup8Stock).filter(Grup8Stock.user_id == current_user.id).all()
    sync_global_states_to_list(db, stocks, datetime.now().strftime("%Y-%m-%d"))
    return stocks

@router.delete("/users/me/grup8/{stock_code}")
def delete_grup8_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup8 = (
        db.query(Grup8Stock)
        .filter(
            Grup8Stock.user_id == current_user.id, Grup8Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup8:
        raise HTTPException(status_code=404, detail="Grup8 stock not found")

    db.delete(db_grup8)
    db.commit()
    return {"message": "Grup8 stock deleted successfully"}

@router.put("/users/me/grup8/{stock_code}", response_model=Grup8StockSchema)
def update_grup8_stock(
    stock_code: str,
    grup8_data: Grup8StockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup8 = (
        db.query(Grup8Stock)
        .filter(
            Grup8Stock.user_id == current_user.id, Grup8Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup8:
        raise HTTPException(status_code=404, detail="Grup8 stock not found")

    update_data = grup8_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_grup8, key, value)

    db.commit()
    db.refresh(db_grup8)
    return db_grup8

@router.post("/users/me/grup1", response_model=Grup1StockSchema)
def add_grup1_stock(
    grup1: Grup1StockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup1 = (
        db.query(Grup1Stock)
        .filter(
            Grup1Stock.user_id == current_user.id,
            Grup1Stock.stock_code == grup1.stock_code,
        )
        .first()
    )
    if db_grup1:
        raise HTTPException(status_code=400, detail="Stock already in grup1 list")

    db_grup1 = Grup1Stock(user_id=current_user.id, stock_code=grup1.stock_code)
    db.add(db_grup1)
    db.commit()
    db.refresh(db_grup1)
    return db_grup1

@router.get("/users/me/grup1", response_model=List[Grup1StockSchema])
def get_grup1_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    stocks = db.query(Grup1Stock).filter(Grup1Stock.user_id == current_user.id).all()
    sync_global_states_to_list(db, stocks, datetime.now().strftime("%Y-%m-%d"))
    return stocks

@router.delete("/users/me/grup1/{stock_code}")
def delete_grup1_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup1 = (
        db.query(Grup1Stock)
        .filter(
            Grup1Stock.user_id == current_user.id, Grup1Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup1:
        raise HTTPException(status_code=404, detail="Grup1 stock not found")

    db.delete(db_grup1)
    db.commit()
    return {"message": "Grup1 stock deleted successfully"}

@router.put("/users/me/grup1/{stock_code}", response_model=Grup1StockSchema)
def update_grup1_stock(
    stock_code: str,
    grup1_data: Grup1StockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup1 = (
        db.query(Grup1Stock)
        .filter(
            Grup1Stock.user_id == current_user.id, Grup1Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup1:
        raise HTTPException(status_code=404, detail="Grup1 stock not found")

    update_data = grup1_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_grup1, key, value)

    db.commit()
    db.refresh(db_grup1)
    return db_grup1

@router.post("/users/me/grup2", response_model=Grup2StockSchema)
def add_grup2_stock(
    grup2: Grup2StockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup2 = (
        db.query(Grup2Stock)
        .filter(
            Grup2Stock.user_id == current_user.id,
            Grup2Stock.stock_code == grup2.stock_code,
        )
        .first()
    )
    if db_grup2:
        raise HTTPException(status_code=400, detail="Stock already in grup2 list")

    db_grup2 = Grup2Stock(user_id=current_user.id, stock_code=grup2.stock_code)
    db.add(db_grup2)
    db.commit()
    db.refresh(db_grup2)
    return db_grup2

@router.get("/users/me/grup2", response_model=List[Grup2StockSchema])
def get_grup2_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    stocks = db.query(Grup2Stock).filter(Grup2Stock.user_id == current_user.id).all()
    sync_global_states_to_list(db, stocks, datetime.now().strftime("%Y-%m-%d"))
    return stocks

@router.delete("/users/me/grup2/{stock_code}")
def delete_grup2_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup2 = (
        db.query(Grup2Stock)
        .filter(
            Grup2Stock.user_id == current_user.id, Grup2Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup2:
        raise HTTPException(status_code=404, detail="Grup2 stock not found")

    db.delete(db_grup2)
    db.commit()
    return {"message": "Grup2 stock deleted successfully"}

@router.put("/users/me/grup2/{stock_code}", response_model=Grup2StockSchema)
def update_grup2_stock(
    stock_code: str,
    grup2_data: Grup2StockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup2 = (
        db.query(Grup2Stock)
        .filter(
            Grup2Stock.user_id == current_user.id, Grup2Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup2:
        raise HTTPException(status_code=404, detail="Grup2 stock not found")

    update_data = grup2_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_grup2, key, value)

    db.commit()
    db.refresh(db_grup2)
    return db_grup2

@router.post("/users/me/grup3", response_model=Grup3StockSchema)
def add_grup3_stock(
    grup3: Grup3StockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup3 = (
        db.query(Grup3Stock)
        .filter(
            Grup3Stock.user_id == current_user.id,
            Grup3Stock.stock_code == grup3.stock_code,
        )
        .first()
    )
    if db_grup3:
        raise HTTPException(status_code=400, detail="Stock already in grup3 list")

    db_grup3 = Grup3Stock(user_id=current_user.id, stock_code=grup3.stock_code)
    db.add(db_grup3)
    db.commit()
    db.refresh(db_grup3)
    return db_grup3

@router.get("/users/me/grup3", response_model=List[Grup3StockSchema])
def get_grup3_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    stocks = db.query(Grup3Stock).filter(Grup3Stock.user_id == current_user.id).all()
    sync_global_states_to_list(db, stocks, datetime.now().strftime("%Y-%m-%d"))
    return stocks

@router.delete("/users/me/grup3/{stock_code}")
def delete_grup3_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup3 = (
        db.query(Grup3Stock)
        .filter(
            Grup3Stock.user_id == current_user.id, Grup3Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup3:
        raise HTTPException(status_code=404, detail="Grup3 stock not found")

    db.delete(db_grup3)
    db.commit()
    return {"message": "Grup3 stock deleted successfully"}

@router.put("/users/me/grup3/{stock_code}", response_model=Grup3StockSchema)
def update_grup3_stock(
    stock_code: str,
    grup3_data: Grup3StockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup3 = (
        db.query(Grup3Stock)
        .filter(
            Grup3Stock.user_id == current_user.id, Grup3Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup3:
        raise HTTPException(status_code=404, detail="Grup3 stock not found")

    update_data = grup3_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_grup3, key, value)

    db.commit()
    db.refresh(db_grup3)
    return db_grup3

@router.post("/users/me/grup4", response_model=Grup4StockSchema)
def add_grup4_stock(
    grup4: Grup4StockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup4 = (
        db.query(Grup4Stock)
        .filter(
            Grup4Stock.user_id == current_user.id,
            Grup4Stock.stock_code == grup4.stock_code,
        )
        .first()
    )
    if db_grup4:
        raise HTTPException(status_code=400, detail="Stock already in grup4 list")

    db_grup4 = Grup4Stock(user_id=current_user.id, stock_code=grup4.stock_code)
    db.add(db_grup4)
    db.commit()
    db.refresh(db_grup4)
    return db_grup4

@router.get("/users/me/grup4", response_model=List[Grup4StockSchema])
def get_grup4_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    stocks = db.query(Grup4Stock).filter(Grup4Stock.user_id == current_user.id).all()
    sync_global_states_to_list(db, stocks, datetime.now().strftime("%Y-%m-%d"))
    return stocks

@router.delete("/users/me/grup4/{stock_code}")
def delete_grup4_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup4 = (
        db.query(Grup4Stock)
        .filter(
            Grup4Stock.user_id == current_user.id, Grup4Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup4:
        raise HTTPException(status_code=404, detail="Grup4 stock not found")

    db.delete(db_grup4)
    db.commit()
    return {"message": "Grup4 stock deleted successfully"}

@router.put("/users/me/grup4/{stock_code}", response_model=Grup4StockSchema)
def update_grup4_stock(
    stock_code: str,
    grup4_data: Grup4StockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup4 = (
        db.query(Grup4Stock)
        .filter(
            Grup4Stock.user_id == current_user.id, Grup4Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup4:
        raise HTTPException(status_code=404, detail="Grup4 stock not found")

    update_data = grup4_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_grup4, key, value)

    db.commit()
    db.refresh(db_grup4)
    return db_grup4

@router.post("/users/me/grup5", response_model=Grup5StockSchema)
def add_grup5_stock(
    grup5: Grup5StockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup5 = (
        db.query(Grup5Stock)
        .filter(
            Grup5Stock.user_id == current_user.id,
            Grup5Stock.stock_code == grup5.stock_code,
        )
        .first()
    )
    if db_grup5:
        raise HTTPException(status_code=400, detail="Stock already in grup5 list")

    db_grup5 = Grup5Stock(user_id=current_user.id, stock_code=grup5.stock_code)
    db.add(db_grup5)
    db.commit()
    db.refresh(db_grup5)
    return db_grup5

@router.get("/users/me/grup5", response_model=List[Grup5StockSchema])
def get_grup5_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    stocks = db.query(Grup5Stock).filter(Grup5Stock.user_id == current_user.id).all()
    sync_global_states_to_list(db, stocks, datetime.now().strftime("%Y-%m-%d"))
    return stocks

@router.delete("/users/me/grup5/{stock_code}")
def delete_grup5_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup5 = (
        db.query(Grup5Stock)
        .filter(
            Grup5Stock.user_id == current_user.id, Grup5Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup5:
        raise HTTPException(status_code=404, detail="Grup5 stock not found")

    db.delete(db_grup5)
    db.commit()
    return {"message": "Grup5 stock deleted successfully"}

@router.put("/users/me/grup5/{stock_code}", response_model=Grup5StockSchema)
def update_grup5_stock(
    stock_code: str,
    grup5_data: Grup5StockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup5 = (
        db.query(Grup5Stock)
        .filter(
            Grup5Stock.user_id == current_user.id, Grup5Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup5:
        raise HTTPException(status_code=404, detail="Grup5 stock not found")

    update_data = grup5_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_grup5, key, value)

    db.commit()
    db.refresh(db_grup5)
    return db_grup5

@router.post("/users/me/grup6", response_model=Grup6StockSchema)
def add_grup6_stock(
    grup6: Grup6StockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup6 = (
        db.query(Grup6Stock)
        .filter(
            Grup6Stock.user_id == current_user.id,
            Grup6Stock.stock_code == grup6.stock_code,
        )
        .first()
    )
    if db_grup6:
        raise HTTPException(status_code=400, detail="Stock already in grup6 list")

    db_grup6 = Grup6Stock(user_id=current_user.id, stock_code=grup6.stock_code)
    db.add(db_grup6)
    db.commit()
    db.refresh(db_grup6)
    return db_grup6

@router.get("/users/me/grup6", response_model=List[Grup6StockSchema])
def get_grup6_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    stocks = db.query(Grup6Stock).filter(Grup6Stock.user_id == current_user.id).all()
    sync_global_states_to_list(db, stocks, datetime.now().strftime("%Y-%m-%d"))
    return stocks

@router.delete("/users/me/grup6/{stock_code}")
def delete_grup6_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup6 = (
        db.query(Grup6Stock)
        .filter(
            Grup6Stock.user_id == current_user.id, Grup6Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup6:
        raise HTTPException(status_code=404, detail="Grup6 stock not found")

    db.delete(db_grup6)
    db.commit()
    return {"message": "Grup6 stock deleted successfully"}

@router.put("/users/me/grup6/{stock_code}", response_model=Grup6StockSchema)
def update_grup6_stock(
    stock_code: str,
    grup6_data: Grup6StockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup6 = (
        db.query(Grup6Stock)
        .filter(
            Grup6Stock.user_id == current_user.id, Grup6Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup6:
        raise HTTPException(status_code=404, detail="Grup6 stock not found")

    update_data = grup6_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_grup6, key, value)

    db.commit()
    db.refresh(db_grup6)
    return db_grup6

@router.post("/users/me/grup7", response_model=Grup7StockSchema)
def add_grup7_stock(
    grup7: Grup7StockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup7 = (
        db.query(Grup7Stock)
        .filter(
            Grup7Stock.user_id == current_user.id,
            Grup7Stock.stock_code == grup7.stock_code,
        )
        .first()
    )
    if db_grup7:
        raise HTTPException(status_code=400, detail="Stock already in grup7 list")

    db_grup7 = Grup7Stock(user_id=current_user.id, stock_code=grup7.stock_code)
    db.add(db_grup7)
    db.commit()
    db.refresh(db_grup7)
    return db_grup7

@router.get("/users/me/grup7", response_model=List[Grup7StockSchema])
def get_grup7_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    stocks = db.query(Grup7Stock).filter(Grup7Stock.user_id == current_user.id).all()
    sync_global_states_to_list(db, stocks, datetime.now().strftime("%Y-%m-%d"))
    return stocks

@router.delete("/users/me/grup7/{stock_code}")
def delete_grup7_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup7 = (
        db.query(Grup7Stock)
        .filter(
            Grup7Stock.user_id == current_user.id, Grup7Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup7:
        raise HTTPException(status_code=404, detail="Grup7 stock not found")

    db.delete(db_grup7)
    db.commit()
    return {"message": "Grup7 stock deleted successfully"}

@router.put("/users/me/grup7/{stock_code}", response_model=Grup7StockSchema)
def update_grup7_stock(
    stock_code: str,
    grup7_data: Grup7StockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup7 = (
        db.query(Grup7Stock)
        .filter(
            Grup7Stock.user_id == current_user.id, Grup7Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup7:
        raise HTTPException(status_code=404, detail="Grup7 stock not found")

    update_data = grup7_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_grup7, key, value)

    db.commit()
    db.refresh(db_grup7)
    return db_grup7

@router.post("/users/me/grup9", response_model=Grup9StockSchema)
def add_grup9_stock(
    grup9: Grup9StockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup9 = (
        db.query(Grup9Stock)
        .filter(
            Grup9Stock.user_id == current_user.id,
            Grup9Stock.stock_code == grup9.stock_code,
        )
        .first()
    )
    if db_grup9:
        raise HTTPException(status_code=400, detail="Stock already in grup9 list")

    db_grup9 = Grup9Stock(user_id=current_user.id, stock_code=grup9.stock_code)
    db.add(db_grup9)
    db.commit()
    db.refresh(db_grup9)
    return db_grup9

@router.get("/users/me/grup9", response_model=List[Grup9StockSchema])
def get_grup9_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    stocks = db.query(Grup9Stock).filter(Grup9Stock.user_id == current_user.id).all()
    sync_global_states_to_list(db, stocks, datetime.now().strftime("%Y-%m-%d"))
    return stocks

@router.delete("/users/me/grup9/{stock_code}")
def delete_grup9_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup9 = (
        db.query(Grup9Stock)
        .filter(
            Grup9Stock.user_id == current_user.id, Grup9Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup9:
        raise HTTPException(status_code=404, detail="Grup9 stock not found")

    db.delete(db_grup9)
    db.commit()
    return {"message": "Grup9 stock deleted successfully"}

@router.put("/users/me/grup9/{stock_code}", response_model=Grup9StockSchema)
def update_grup9_stock(
    stock_code: str,
    grup9_data: Grup9StockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup9 = (
        db.query(Grup9Stock)
        .filter(
            Grup9Stock.user_id == current_user.id, Grup9Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup9:
        raise HTTPException(status_code=404, detail="Grup9 stock not found")

    update_data = grup9_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_grup9, key, value)

    db.commit()
    db.refresh(db_grup9)
    return db_grup9

@router.post("/users/me/grup10", response_model=Grup10StockSchema)
def add_grup10_stock(
    grup10: Grup10StockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup10 = (
        db.query(Grup10Stock)
        .filter(
            Grup10Stock.user_id == current_user.id,
            Grup10Stock.stock_code == grup10.stock_code,
        )
        .first()
    )
    if db_grup10:
        raise HTTPException(status_code=400, detail="Stock already in grup10 list")

    db_grup10 = Grup10Stock(user_id=current_user.id, stock_code=grup10.stock_code)
    db.add(db_grup10)
    db.commit()
    db.refresh(db_grup10)
    return db_grup10

@router.delete("/users/me/grup10/{stock_code}")
def delete_grup10_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup10 = (
        db.query(Grup10Stock)
        .filter(
            Grup10Stock.user_id == current_user.id, Grup10Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup10:
        raise HTTPException(status_code=404, detail="Grup10 stock not found")

    db.delete(db_grup10)
    db.commit()
    return {"message": "Grup10 stock deleted successfully"}

@router.put("/users/me/grup10/{stock_code}", response_model=Grup10StockSchema)
def update_grup10_stock(
    stock_code: str,
    grup10_data: Grup10StockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup10 = (
        db.query(Grup10Stock)
        .filter(
            Grup10Stock.user_id == current_user.id, Grup10Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup10:
        raise HTTPException(status_code=404, detail="Grup10 stock not found")

    update_data = grup10_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_grup10, key, value)

    db.commit()
    db.refresh(db_grup10)
    return db_grup10

@router.get("/users/me/grup10", response_model=List[Grup10StockSchema])
def get_grup10_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    stocks = db.query(Grup10Stock).filter(Grup10Stock.user_id == current_user.id).all()
    sync_global_states_to_list(db, stocks, datetime.now().strftime("%Y-%m-%d"))
    return stocks

@router.post("/users/me/grup11", response_model=Grup11StockSchema)
def add_grup11_stock(
    grup11: Grup11StockCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup11 = (
        db.query(Grup11Stock)
        .filter(
            Grup11Stock.user_id == current_user.id,
            Grup11Stock.stock_code == grup11.stock_code,
        )
        .first()
    )
    if db_grup11:
        raise HTTPException(status_code=400, detail="Stock already in grup11 list")

    db_grup11 = Grup11Stock(user_id=current_user.id, stock_code=grup11.stock_code)
    db.add(db_grup11)
    db.commit()
    db.refresh(db_grup11)
    return db_grup11

@router.delete("/users/me/grup11/{stock_code}")
def delete_grup11_stock(
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup11 = (
        db.query(Grup11Stock)
        .filter(
            Grup11Stock.user_id == current_user.id, Grup11Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup11:
        raise HTTPException(status_code=404, detail="Grup11 stock not found")

    db.delete(db_grup11)
    db.commit()
    return {"message": "Grup11 stock deleted successfully"}

@router.put("/users/me/grup11/{stock_code}", response_model=Grup11StockSchema)
def update_grup11_stock(
    stock_code: str,
    grup11_data: Grup11StockUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    db_grup11 = (
        db.query(Grup11Stock)
        .filter(
            Grup11Stock.user_id == current_user.id, Grup11Stock.stock_code == stock_code
        )
        .first()
    )
    if not db_grup11:
        raise HTTPException(status_code=404, detail="Grup11 stock not found")

    update_data = grup11_data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_grup11, key, value)

    db.commit()
    db.refresh(db_grup11)
    return db_grup11

@router.get("/users/me/grup11", response_model=List[Grup11StockSchema])
def get_grup11_stocks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    stocks = db.query(Grup11Stock).filter(Grup11Stock.user_id == current_user.id).all()
    sync_global_states_to_list(db, stocks, datetime.now().strftime("%Y-%m-%d"))
    return stocks

@router.get(
    "/api/stock-sim/holdings", response_model=List[StockSimulationHoldingSchema]
)
def get_stock_sim_holdings(
    db: Session = Depends(get_db), current_user: UserSchema = Depends(get_current_user)
):
    return (
        db.query(StockSimulationHolding)
        .filter(StockSimulationHolding.user_id == current_user.id)
        .all()
    )

@router.get("/api/stock-sim/history", response_model=List[StockSimulationHistorySchema])
def get_stock_sim_history(
    db: Session = Depends(get_db), current_user: UserSchema = Depends(get_current_user)
):
    return (
        db.query(StockSimulationHistory)
        .filter(StockSimulationHistory.user_id == current_user.id)
        .order_by(StockSimulationHistory.sell_date.desc())
        .all()
    )

@router.post("/api/stock-sim/buy")
async def buy_stock_sim(
    payload: StockSimBuy,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    # 1. Get stock info
    try:
        stock_info = await get_stock_info(payload.stock_code, db)
    except HTTPException:
        raise HTTPException(
            status_code=404, detail=f"Stock code {payload.stock_code} not found."
        )

    # 2. Check previous day closing price for +/- 10% validation
    latest_data = None
    try:
        latest_data = await get_latest_stock_data(payload.stock_code)
    except HTTPException:
        # If no latest data, we can't validate. Log it and continue.
        print(
            f"Could not retrieve previous day's closing price for validation for stock {payload.stock_code}. Skipping validation."
        )

    if latest_data:
        prev_close = latest_data.get("closing_price", 0.0)
        if prev_close > 0:
            if not (prev_close * 0.9 <= payload.buy_price <= prev_close * 1.1):
                raise HTTPException(
                    status_code=400,
                    detail=f"Buy price must be within 10% of previous close ({prev_close}).",
                )

    # 3. Check real-time price
    try:
        stock_id_param = (
            f"tse_{payload.stock_code}.tw"
            if stock_info.trade_market == "TWSE"
            else f"otc_{payload.stock_code}.tw"
        )
        realtime_data = await get_twstock_realtime(stock_id_param)
        realtime_price_str = realtime_data.get("msgArray", [{}])[0].get("z")
        if not realtime_price_str or realtime_price_str == "-":
            raise HTTPException(
                status_code=404, detail="Could not fetch real-time price."
            )
        realtime_price = float(realtime_price_str)
    except (IndexError, KeyError, ValueError):
        raise HTTPException(
            status_code=404, detail="Error parsing real-time price data."
        )

    # 4. Validate buy condition from prompt
    if payload.buy_price < realtime_price:
        raise HTTPException(
            status_code=400,
            detail=f"Buy failed. Your price {payload.buy_price} is lower than real-time price {realtime_price}.",
        )

    # If the user's buy price is higher than the real-time price, the transaction
    # should be executed at the more favorable real-time price.
    transaction_price = realtime_price

    # 5. Check cash and adjust quantity
    user = db.query(User).filter(User.id == current_user.id).first()
    buy_quantity = payload.quantity
    buy_cost = transaction_price * buy_quantity * 1000 * 1.001425

    while buy_cost > user.cash:
        buy_quantity -= 1
        buy_cost = transaction_price * buy_quantity * 1000 * 1.001425
        if buy_quantity <= 0:
            raise HTTPException(
                status_code=400, detail="Insufficient funds to buy even one unit."
            )

    # 6. Create holding
    user.cash -= buy_cost
    new_holding = StockSimulationHolding(
        user_id=user.id,
        stock_code=payload.stock_code,
        stock_name=stock_info.stock_name,
        buy_price=transaction_price,
        quantity=buy_quantity,
        buy_date=datetime.now().strftime("%Y-%m-%d"),
        buy_cost=buy_cost,
    )
    db.add(new_holding)
    db.commit()
    db.refresh(user)
    db.refresh(new_holding)

    return {
        "message": f"Successfully bought {buy_quantity} units of {stock_info.stock_name}.",
        "new_cash": user.cash,
        "holding": new_holding,
    }

@router.post("/api/stock-sim/sell")
async def sell_stock_sim(
    payload: StockSimSell,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    # 1. Get the holding
    holding = (
        db.query(StockSimulationHolding)
        .filter(
            StockSimulationHolding.id == payload.holding_id,
            StockSimulationHolding.user_id == current_user.id,
        )
        .first()
    )

    if not holding:
        raise HTTPException(status_code=404, detail="Holding not found.")
    if payload.quantity > holding.quantity:
        raise HTTPException(
            status_code=400, detail="Cannot sell more units than you own."
        )

    # 2. Get stock info for market type
    stock_info = (
        db.query(TWStock).filter(TWStock.stock_code == holding.stock_code).first()
    )
    if not stock_info:
        raise HTTPException(
            status_code=404,
            detail=f"Stock info for {holding.stock_code} not found in DB.",
        )

    # 3. Check real-time price
    try:
        stock_id_param = (
            f"tse_{holding.stock_code}.tw"
            if stock_info.trade_market == "TWSE"
            else f"otc_{holding.stock_code}.tw"
        )
        realtime_data = await get_twstock_realtime(stock_id_param)
        realtime_price_str = realtime_data.get("msgArray", [{}])[0].get("z")
        if not realtime_price_str or realtime_price_str == "-":
            raise HTTPException(
                status_code=404, detail="Could not fetch real-time price for selling."
            )
        realtime_price = float(realtime_price_str)
    except (IndexError, KeyError, ValueError):
        raise HTTPException(
            status_code=404, detail="Error parsing real-time price data for selling."
        )

    # 4. Validate sell condition from prompt (assuming it means limit order is met)
    if payload.sell_price > realtime_price:
        raise HTTPException(
            status_code=400,
            detail=f"Sell order not executed. Your price {payload.sell_price} is higher than real-time price {realtime_price}.",
        )

    # 5. Process the sale
    sell_revenue = payload.sell_price * payload.quantity * 1000 * (1 - 0.001425 - 0.003)

    # Pro-rate the original buy cost for the units being sold
    original_cost_per_unit = holding.buy_cost / holding.quantity
    cost_of_sold_units = original_cost_per_unit * payload.quantity

    profit_loss = sell_revenue - cost_of_sold_units

    user = db.query(User).filter(User.id == current_user.id).first()
    user.cash += sell_revenue

    # Create history record
    history_record = StockSimulationHistory(
        user_id=user.id,
        stock_code=holding.stock_code,
        stock_name=holding.stock_name,
        buy_price=holding.buy_price,
        sell_price=payload.sell_price,
        quantity=payload.quantity,
        profit_loss=profit_loss,
        buy_date=holding.buy_date,
        sell_date=datetime.now().strftime("%Y-%m-%d"),
    )
    db.add(history_record)

    # 6. Update or delete holding
    if payload.quantity == holding.quantity:
        db.delete(holding)
    else:
        holding.quantity -= payload.quantity
        holding.buy_cost -= cost_of_sold_units  # Adjust the cost basis
        db.commit()

    db.commit()
    db.refresh(user)

    return {
        "message": f"Successfully sold {payload.quantity} units of {holding.stock_name}.",
        "new_cash": user.cash,
        "profit_loss": profit_loss,
    }

@router.post("/api/stock-sim/reset")
async def reset_stock_sim(
    db: Session = Depends(get_db), current_user: UserSchema = Depends(get_current_user)
):
    # 1. Delete all holdings for the user
    db.query(StockSimulationHolding).filter(
        StockSimulationHolding.user_id == current_user.id
    ).delete(synchronize_session=False)

    # 2. Delete all history for the user
    db.query(StockSimulationHistory).filter(
        StockSimulationHistory.user_id == current_user.id
    ).delete(synchronize_session=False)

    # 3. Reset user's cash
    user = db.query(User).filter(User.id == current_user.id).first()
    if user:
        user.cash = 1000000.0
        db.commit()
        db.refresh(user)
        return {"message": "Stock simulation has been reset.", "new_cash": user.cash}
    else:
        # This case should ideally not be reached if get_current_user works
        raise HTTPException(status_code=404, detail="User not found.")


class StockSimRecordHistory(BaseModel):
    stock_code: str
    stock_name: str = ""
    buy_price: float
    sell_price: float
    quantity: int
    buy_date: str = ""


@router.post("/api/stock-sim/record_history", response_model=StockSimulationHistorySchema)
async def record_stock_sim_history(
    payload: StockSimRecordHistory,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    if payload.buy_price <= 0 or payload.sell_price <= 0 or payload.quantity <= 0:
        raise HTTPException(status_code=400, detail="價格與張數必須大於 0")

    stock_name = payload.stock_name.strip()
    if not stock_name:
        info = db.query(TWStock).filter(TWStock.stock_code == payload.stock_code.strip()).first()
        stock_name = info.stock_name if info else payload.stock_code.strip()

    buy_cost = payload.buy_price * payload.quantity * 1000 * 1.001425
    sell_revenue = payload.sell_price * payload.quantity * 1000 * (1 - 0.001425 - 0.003)
    profit_loss = round(sell_revenue - buy_cost)
    today_str = datetime.now().strftime("%Y-%m-%d")

    history_record = StockSimulationHistory(
        user_id=current_user.id,
        stock_code=payload.stock_code.strip(),
        stock_name=stock_name,
        buy_price=payload.buy_price,
        sell_price=payload.sell_price,
        quantity=payload.quantity,
        profit_loss=profit_loss,
        buy_date=payload.buy_date.strip() or today_str,
        sell_date=today_str,
    )
    db.add(history_record)
    db.commit()
    db.refresh(history_record)
    return history_record


@router.delete("/api/stock-sim/history/{history_id}")
async def delete_stock_sim_history(
    history_id: int,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    record = (
        db.query(StockSimulationHistory)
        .filter(
            StockSimulationHistory.id == history_id,
            StockSimulationHistory.user_id == current_user.id,
        )
        .first()
    )
    if not record:
        raise HTTPException(status_code=404, detail="交易歷史記錄不存在")
    db.delete(record)
    db.commit()
    return {"message": "已刪除交易歷史記錄"}


class CustomSectorCreate(BaseModel):
    name: str


class CustomSectorStockCreate(BaseModel):
    stock_code: str


class CustomSectorStockUpdate(BaseModel):
    realtime_price: Optional[float] = None


@router.get("/users/me/custom_sectors")
def get_custom_sectors(
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    rows = (
        db.query(UserCustomSector)
        .filter(UserCustomSector.user_id == current_user.id)
        .order_by(UserCustomSector.id.asc())
        .all()
    )
    return [{"id": r.id, "name": r.name} for r in rows]


@router.post("/users/me/custom_sectors")
def create_custom_sector(
    payload: CustomSectorCreate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="類股名稱不可為空")
    existing = (
        db.query(UserCustomSector)
        .filter(UserCustomSector.user_id == current_user.id, UserCustomSector.name == name)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="此類股名稱已存在")
    sector = UserCustomSector(user_id=current_user.id, name=name)
    db.add(sector)
    db.commit()
    db.refresh(sector)
    return {"id": sector.id, "name": sector.name}


@router.delete("/users/me/custom_sectors/{sector_id}")
def delete_custom_sector(
    sector_id: int,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    sector = (
        db.query(UserCustomSector)
        .filter(UserCustomSector.id == sector_id, UserCustomSector.user_id == current_user.id)
        .first()
    )
    if not sector:
        raise HTTPException(status_code=404, detail="找不到此類股")
    db.query(UserCustomSectorStock).filter(UserCustomSectorStock.sector_id == sector.id).delete()
    db.delete(sector)
    db.commit()
    return {"message": "已刪除類股"}


@router.get("/users/me/custom_sectors/{sector_id}/stocks")
def get_custom_sector_stocks(
    sector_id: int,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    sector = (
        db.query(UserCustomSector)
        .filter(UserCustomSector.id == sector_id, UserCustomSector.user_id == current_user.id)
        .first()
    )
    if not sector:
        raise HTTPException(status_code=404, detail="找不到此類股")
    rows = (
        db.query(UserCustomSectorStock)
        .filter(UserCustomSectorStock.sector_id == sector_id, UserCustomSectorStock.user_id == current_user.id)
        .all()
    )
    return [{"id": r.id, "stock_code": r.stock_code, "realtime_price": r.realtime_price} for r in rows]


@router.post("/users/me/custom_sectors/{sector_id}/stocks")
def add_custom_sector_stock(
    sector_id: int,
    payload: CustomSectorStockCreate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    sector = (
        db.query(UserCustomSector)
        .filter(UserCustomSector.id == sector_id, UserCustomSector.user_id == current_user.id)
        .first()
    )
    if not sector:
        raise HTTPException(status_code=404, detail="找不到此類股")
    code = payload.stock_code.strip()
    existing = (
        db.query(UserCustomSectorStock)
        .filter(
            UserCustomSectorStock.sector_id == sector_id,
            UserCustomSectorStock.user_id == current_user.id,
            UserCustomSectorStock.stock_code == code,
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="此股票已在類股清單中")
    row = UserCustomSectorStock(sector_id=sector_id, user_id=current_user.id, stock_code=code)
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "stock_code": row.stock_code, "realtime_price": row.realtime_price}


@router.put("/users/me/custom_sectors/{sector_id}/stocks/{stock_code}")
def update_custom_sector_stock(
    sector_id: int,
    stock_code: str,
    payload: CustomSectorStockUpdate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    row = (
        db.query(UserCustomSectorStock)
        .filter(
            UserCustomSectorStock.sector_id == sector_id,
            UserCustomSectorStock.user_id == current_user.id,
            UserCustomSectorStock.stock_code == stock_code,
        )
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="找不到此股票")
    if payload.realtime_price is not None:
        row.realtime_price = payload.realtime_price
    db.commit()
    db.refresh(row)
    return {"id": row.id, "stock_code": row.stock_code, "realtime_price": row.realtime_price}


@router.delete("/users/me/custom_sectors/{sector_id}/stocks/{stock_code}")
def delete_custom_sector_stock(
    sector_id: int,
    stock_code: str,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    row = (
        db.query(UserCustomSectorStock)
        .filter(
            UserCustomSectorStock.sector_id == sector_id,
            UserCustomSectorStock.user_id == current_user.id,
            UserCustomSectorStock.stock_code == stock_code,
        )
        .first()
    )
    if not row:
        raise HTTPException(status_code=404, detail="找不到此股票")
    db.delete(row)
    db.commit()
    return {"message": "已從類股清單移除"}


class CalendarMemoCreate(BaseModel):
    memo_date: str
    title: str
    content: str = ""


class CalendarMemoUpdate(BaseModel):
    title: str
    content: str = ""


@router.get("/api/twstock/calendar_month_summary/{year}/{month}")
def get_calendar_month_summary(
    year: int,
    month: int,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    if month < 1 or month > 12:
        raise HTTPException(status_code=400, detail="月份必須為 1~12")

    month_prefix_dash = f"{year:04d}-{month:02d}"
    month_prefix_compact = f"{year:04d}{month:02d}"

    # 1. Dailydata dates
    dailydata_dates = []
    dailydata_dir = Path("static/assets/twstock/dailydata")
    if dailydata_dir.is_dir():
        for f in dailydata_dir.iterdir():
            if f.is_file() and f.name.startswith(f"STOCK_DAY_ALL_{month_prefix_compact}") and f.name.endswith(".json"):
                d = f.name.replace("STOCK_DAY_ALL_", "").replace(".json", "")
                if len(d) == 8 and d.isdigit():
                    dailydata_dates.append(f"{d[:4]}-{d[4:6]}-{d[6:]}")

    # 2. Predict dates
    predict_dates = []
    predict_dir = Path("static/assets/twstock/trandata_predict")
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if f.is_file() and f.name.startswith(f"predicta_{month_prefix_compact}") and f.name.endswith(".json"):
                d = f.name.replace("predicta_", "").replace(".json", "")
                if len(d) == 8 and d.isdigit():
                    predict_dates.append(f"{d[:4]}-{d[4:6]}-{d[6:]}")

    # 3. 財富汪得福 memo1 files for this month
    memo_files: dict[str, list[str]] = {}
    memo1_dir = Path("static/assets/twstock/memo1")
    if memo1_dir.is_dir():
        for f in sorted(memo1_dir.iterdir(), reverse=True):
            if f.is_file() and f.name.endswith((".md", ".json")):
                # Match YYYY-MM-DD prefix if present
                date_part = f.name[:10]
                if len(date_part) == 10 and date_part.startswith(month_prefix_dash):
                    memo_files.setdefault(date_part, []).append(f.name)

    # 4. User's settled trades (StockSimulationHistory) in this month
    trades_by_date: dict[str, list[dict]] = {}
    trade_rows = (
        db.query(StockSimulationHistory)
        .filter(
            StockSimulationHistory.user_id == current_user.id,
            StockSimulationHistory.sell_date.like(f"{month_prefix_dash}%"),
        )
        .all()
    )
    for t in trade_rows:
        trades_by_date.setdefault(t.sell_date, []).append({
            "id": t.id,
            "stock_code": t.stock_code,
            "stock_name": t.stock_name,
            "buy_price": t.buy_price,
            "sell_price": t.sell_price,
            "quantity": t.quantity,
            "profit_loss": t.profit_loss,
            "buy_date": t.buy_date,
            "sell_date": t.sell_date,
        })

    # 5. User's personal CalendarMemo in this month
    memos_by_date: dict[str, list[dict]] = {}
    memo_rows = (
        db.query(CalendarMemo)
        .filter(
            CalendarMemo.user_id == current_user.id,
            CalendarMemo.memo_date.like(f"{month_prefix_dash}%"),
        )
        .order_by(CalendarMemo.id.asc())
        .all()
    )
    for m in memo_rows:
        memos_by_date.setdefault(m.memo_date, []).append({
            "id": m.id,
            "memo_date": m.memo_date,
            "title": m.title,
            "content": m.content,
        })

    return {
        "dailydata_dates": sorted(set(dailydata_dates)),
        "predict_dates": sorted(set(predict_dates)),
        "memo_files": memo_files,
        "trades_by_date": trades_by_date,
        "memos_by_date": memos_by_date,
    }


@router.post("/users/me/calendar_memos")
def create_calendar_memo(
    payload: CalendarMemoCreate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="備忘標題不可為空")
    memo = CalendarMemo(
        user_id=current_user.id,
        memo_date=payload.memo_date.strip(),
        title=title,
        content=payload.content.strip(),
    )
    db.add(memo)
    db.commit()
    db.refresh(memo)
    return {
        "id": memo.id,
        "memo_date": memo.memo_date,
        "title": memo.title,
        "content": memo.content,
    }


@router.put("/users/me/calendar_memos/{memo_id}")
def update_calendar_memo(
    memo_id: int,
    payload: CalendarMemoUpdate,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    memo = (
        db.query(CalendarMemo)
        .filter(CalendarMemo.id == memo_id, CalendarMemo.user_id == current_user.id)
        .first()
    )
    if not memo:
        raise HTTPException(status_code=404, detail="找不到此備忘")
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="備忘標題不可為空")
    memo.title = title
    memo.content = payload.content.strip()
    db.commit()
    db.refresh(memo)
    return {
        "id": memo.id,
        "memo_date": memo.memo_date,
        "title": memo.title,
        "content": memo.content,
    }


@router.delete("/users/me/calendar_memos/{memo_id}")
def delete_calendar_memo(
    memo_id: int,
    db: Session = Depends(get_db),
    current_user: UserSchema = Depends(get_current_user),
):
    memo = (
        db.query(CalendarMemo)
        .filter(CalendarMemo.id == memo_id, CalendarMemo.user_id == current_user.id)
        .first()
    )
    if not memo:
        raise HTTPException(status_code=404, detail="找不到此備忘")
    db.delete(memo)
    db.commit()
    return {"message": "已刪除行事曆備忘"}

@router.get("/api/twstock_tr_files")
async def get_twstock_tr_files():
    tr_dir = Path("static/assets/twstock/mylist/trrate")
    if not tr_dir.is_dir():
        return []
    files = [
        f.name
        for f in tr_dir.iterdir()
        if f.is_file()
        and f.name.endswith(".json")
        and f.name.startswith("twstocklist_trrate_")
    ]
    return sorted(files, reverse=True)

@router.get("/api/twstock_vol_files")
async def get_twstock_vol_files():
    vol_dir = Path("static/assets/twstock/mylist/volume")
    if not vol_dir.is_dir():
        return []
    files = [
        f.name
        for f in vol_dir.iterdir()
        if f.is_file()
        and f.name.endswith(".json")
        and f.name.startswith("twstocklist_volume_")
    ]
    return sorted(files, reverse=True)

@router.get("/api/twstock_predict_history_dates")
async def get_twstock_predict_history_dates():
    dirs_to_check = [Path("static/assets/twstock/ranklist_predict")]
    dates = set()
    for d in dirs_to_check:
        if not d.is_dir():
            continue
        for f in d.iterdir():
            if f.is_file() and f.name.endswith(".json"):
                target_date = None
                if "_predict1_" in f.name:
                    parts = f.name.replace(".json", "").split("_predict1_")
                    target_date = parts[-1]
                elif f.name.startswith("predict1_cache_"):
                    parts = f.name.replace(".json", "").split("_")
                    target_date = parts[-1]

                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predict_history/{target_date}")
async def get_twstock_predict_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    dirs_to_check = [Path("static/assets/twstock/ranklist_predict")]

    results = []
    for d in dirs_to_check:
        if not d.is_dir():
            continue
        for f in d.iterdir():
            if f.is_file() and f.name.endswith(f"_{target_compact}.json"):
                base_name = None
                if "_predict1_" in f.name:
                    base_short = f.name.replace(f"_{target_compact}.json", "").split(
                        "_predict1_"
                    )[0]
                    base_name = (
                        f"twstock_{base_short}"
                        if not base_short.startswith("twstock_")
                        else base_short
                    )
                elif f.name.startswith("predict1_cache_"):
                    base_name = f.name.replace("predict1_cache_", "").replace(
                        f"_{target_compact}.json", ""
                    )

            if base_name:
                with open(f, "r") as json_file:
                    try:
                        data = json.load(json_file)
                        results.append(
                            {
                                "source_list": base_name,
                                "date": data.get("date", target_date),
                                "predictions": data.get("predictions", []),
                            }
                        )
                    except Exception as e:
                        print(f"Error reading cache file {f.name}: {e}")

    if not results:
        raise HTTPException(status_code=404, detail="History not found")

    # Sort results by source_list descending
    results.sort(key=lambda x: x["source_list"], reverse=True)
    return results

@router.get("/api/twstock_predict1/{filename}")
async def get_twstock_predict1(filename: str):
    import json
    import yfinance as yf
    import logging
    from datetime import date, timedelta

    if filename.startswith("twstock_vol_"):
        file_path = Path("static/assets/twstock/ranklist") / filename
        cache_dir = Path("static/assets/twstock/ranklist_predict")
    else:
        file_path = Path("static/assets/twstock/ranklist") / filename
        cache_dir = Path("static/assets/twstock/ranklist_predict")

    cache_dir.mkdir(parents=True, exist_ok=True)

    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    # Get holidays
    holidays = await get_holidays()

    # Calculate next transaction day
    current_date = date.today()
    next_day = current_date + timedelta(days=1)
    while True:
        if next_day.weekday() < 5 and next_day not in holidays:
            break
        next_day += timedelta(days=1)

    # Check cache first
    base_filename = filename.replace(".json", "")
    base_short = (
        base_filename.replace("twstock_", "")
        if base_filename.startswith("twstock_")
        else base_filename
    )
    target_date_compact = next_day.strftime("%Y%m%d")
    cache_filename = f"{base_short}_predict1_{target_date_compact}.json"
    cache_path = cache_dir / cache_filename
    target_date_str = next_day.isoformat()

    if cache_path.is_file():
        try:
            with open(cache_path, "r") as f:
                cached_data = json.load(f)
            if cached_data.get("date") == target_date_str:
                return {
                    "date": target_date_str,
                    "predictions": cached_data.get("predictions", []),
                }
        except Exception:
            pass  # Ignore cache read errors and recalculate

    with open(file_path, "r") as f:
        stock_ids = json.load(f)

    # Limit to 300 stocks to prevent excessive API calls and timeout
    stock_ids = stock_ids[:300]

    # Taiwan stocks could be .TW (TWSE) or .TWO (OTC). We will fetch both.
    tickers = [f"{sid}.TW" for sid in stock_ids] + [f"{sid}.TWO" for sid in stock_ids]

    # Download 1 month data to ensure we get at least 20 trading days
    logging.getLogger("yfinance").setLevel(
        logging.CRITICAL
    )  # Suppress warnings for delisted/not found

    data = yf.download(tickers, period="1mo", progress=False, threads=True)

    results = []
    if "Close" in data:
        close_data = data["Close"]
        for sid in stock_ids:
            ticker_tw = f"{sid}.TW"
            ticker_two = f"{sid}.TWO"
            valid_ticker = None

            if ticker_tw in close_data and not close_data[ticker_tw].dropna().empty:
                valid_ticker = ticker_tw
            elif ticker_two in close_data and not close_data[ticker_two].dropna().empty:
                valid_ticker = ticker_two

            if valid_ticker:
                series = close_data[valid_ticker].dropna()
                if len(series) >= 20:
                    # Calculate simple return based on latest 20 trading days
                    recent_20 = series.tail(20)
                    if recent_20.iloc[0] > 0:  # Prevent division by zero
                        ret = (recent_20.iloc[-1] - recent_20.iloc[0]) / recent_20.iloc[
                            0
                        ]
                        results.append(
                            {
                                "stock_id": sid,
                                "score": float(ret),
                                "current_price": float(recent_20.iloc[-1]),
                            }
                        )

    top_12 = sorted(results, key=lambda x: x["score"], reverse=True)[:12]

    # Save to cache
    try:
        with open(cache_path, "w") as f:
            json.dump({"date": target_date_str, "predictions": top_12}, f)
    except Exception as e:
        print(f"Error saving prediction cache: {e}")

    return {"date": target_date_str, "predictions": top_12}

@router.post("/api/twstock/update_obv_state/{group_name}")
async def trigger_update_obv_state(
    group_name: str,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
):
    """Triggers the background task to fetch history and calculate observe stocks states for a specific group."""
    background_tasks.add_task(update_observe_stocks, group_name)
    return {"message": f"Update for {group_name} started in the background."}

@router.get("/api/twstock/previous_day_close/{stock_code}")
async def get_previous_day_close(stock_code: str, db: Session = Depends(get_db)):
    """
    Gets the closing price of a stock from the last trading day.
    It automatically searches back up to 5 trading days to find the most recent data.
    """
    try:
        stock_info = await get_stock_info(stock_code, db)
    except HTTPException as e:
        raise HTTPException(
            status_code=e.status_code,
            detail=f"Could not get stock info for {stock_code}: {e.detail}",
        )

    price = None
    last_error = ""
    last_checked_day = None

    current_date = datetime.now().date()
    for _ in range(5):  # Try up to 5 previous trading days
        previous_trading_day = await get_previous_trading_day(current_date)
        last_checked_day = previous_trading_day

        async with httpx.AsyncClient() as client:
            # Attempt to fetch from TWSE
            if stock_info.trade_market == "TWSE":
                date_str = previous_trading_day.strftime("%Y%m%d")
                url = f"https://www.twse.com.tw/exchangeReport/STOCK_DAY?response=json&date={date_str}&stockNo={stock_code}"
                try:
                    response = await client.get(url, timeout=10.0)
                    response.raise_for_status()
                    data = response.json()
                    if data.get("stat") == "OK" and data.get("data"):
                        price_str = data["data"][-1][6].replace(",", "")
                        price = float(price_str)
                except Exception as e:
                    last_error = (
                        f"Error fetching TWSE for {stock_code} on {date_str}: {e}"
                    )
                    print(last_error)

            # If not found or market is TPEX
            if price is None:
                roc_year = previous_trading_day.year - 1911
                date_str = f"{roc_year}/{previous_trading_day.strftime('%m/%d')}"
                url = f"https://www.tpex.org.tw/web/stock/aftertrading/daily_close_quotes/stk_quote_result.php?l=zh-tw&d={date_str}&stkno={stock_code}"
                try:
                    headers = {"User-Agent": "Mozilla/5.0"}
                    response = await client.get(url, headers=headers, timeout=10.0)
                    response.raise_for_status()
                    data = response.json()
                    if data.get("aaData") and data["aaData"]:
                        price_str = data["aaData"][0][6].replace(",", "")
                        price = float(price_str)
                except Exception as e:
                    last_error = (
                        f"Error fetching TPEX for {stock_code} on {date_str}: {e}"
                    )
                    print(last_error)

        if price is not None:
            return {
                "stock_code": stock_code,
                "closing_price": price,
                "date": previous_trading_day,
            }

        current_date = previous_trading_day

    raise HTTPException(
        status_code=404,
        detail=f"Could not find closing price for {stock_code} in last 5 trading days. Last checked: {last_checked_day}. Error: {last_error}",
    )

@router.get("/api/twstock/holiday-schedule")
async def get_twstock_holiday_schedule():
    """
    Fetches the holiday schedule from the TWSE API.
    This acts as a proxy to avoid CORS issues in the frontend.
    """
    db = SessionLocal()
    try:
        # We can also call get_holidays to ensure DB is up to date, but we can just return DB contents
        # Assuming get_holidays is called elsewhere, or we can just call it here to sync.
        await get_holidays()  # Sync holidays from API to DB first

        db_holidays = db.query(MarketHoliday).all()
        result = []
        for h in db_holidays:
            dt = datetime.strptime(h.date, "%Y-%m-%d")
            roc_year = dt.year - 1911
            roc_date_str = f"{roc_year:03d}{dt.strftime('%m%d')}"
            result.append({"Date": roc_date_str, "Name": h.name or "Holiday"})
        return result
    except Exception as e:
        print(f"Error in get_twstock_holiday_schedule: {e}")
        raise HTTPException(status_code=500, detail="Error fetching holiday schedule")
    finally:
        db.close()

@router.post("/api/twstock/latest_twse_batch")
async def get_latest_twse_stock_data_batch(payload: StockCodeList):
    stock_codes = payload.stock_codes
    twse_url = "https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL"

    results = {}
    twse_date = None

    twse_data = {}
    try:
        response = await http_client.get(twse_url)
        response.raise_for_status()
        data = response.json()
        if data:
            twse_date = data[0].get("Date")
        twse_data = {
            item.get("Code").strip(): item for item in data if item.get("Code")
        }
    except httpx.RequestError as e:
        print(f"Error fetching from TWSE: {e}")
        # Return empty but valid response on fetch error
        return {"results": {}, "twse_date": None}
    except (ValueError, AttributeError) as e:
        print(f"Error processing JSON from TWSE: {e}")
        # Return empty but valid response on process error
        return {"results": {}, "twse_date": None}

    for stock_code in stock_codes:
        stock_code_stripped = stock_code.strip()

        if stock_code_stripped in twse_data:
            item = twse_data[stock_code_stripped]

            closing_price_str = item.get("ClosingPrice", "0")
            if closing_price_str in ["--", "---", "----", ""]:
                closing_price = 0.0
            else:
                try:
                    closing_price = float(closing_price_str.replace(",", ""))
                except (ValueError, TypeError):
                    closing_price = 0.0

            trade_volume_str = item.get("TradeVolume", "0")
            try:
                trade_volume = round(int(trade_volume_str.replace(",", "")) / 1000)
            except (ValueError, TypeError):
                trade_volume = 0

            item_data = {"closing_price": closing_price, "trade_volume": trade_volume}
            results[stock_code] = item_data

    return {"results": results, "twse_date": twse_date}

@router.post("/api/twstock/latest_tpex_batch")
async def get_latest_tpex_stock_data_batch(payload: StockCodeList):
    stock_codes = payload.stock_codes
    tpex_url = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_quotes"

    results = {}
    tpex_date = None

    tpex_data = {}
    try:
        response = await http_client.get(tpex_url)
        response.raise_for_status()
        data = response.json()
        if data:
            tpex_date = data[0].get("Date")
        tpex_data = {
            item.get("SecuritiesCompanyCode").strip(): item
            for item in data
            if item.get("SecuritiesCompanyCode")
        }
    except httpx.RequestError as e:
        print(f"Error fetching from TPEX: {e}")
        return {"results": {}, "tpex_date": None}
    except (ValueError, AttributeError) as e:
        print(f"Error processing JSON from TPEX: {e}")
        return {"results": {}, "tpex_date": None}

    for stock_code in stock_codes:
        stock_code_stripped = stock_code.strip()

        if stock_code_stripped in tpex_data:
            item = tpex_data[stock_code_stripped]

            closing_price_str = item.get("Close", "0")
            if closing_price_str in ["--", "---", "----", ""]:
                closing_price = 0.0
            else:
                try:
                    closing_price = float(closing_price_str.replace(",", ""))
                except (ValueError, TypeError):
                    closing_price = 0.0

            trade_volume_str = item.get("TradingShares", "0")
            try:
                trade_volume = round(int(trade_volume_str.replace(",", "")) / 1000)
            except (ValueError, TypeError):
                trade_volume = 0

            item_data = {"closing_price": closing_price, "trade_volume": trade_volume}
            results[stock_code] = item_data

    return {"results": results, "tpex_date": tpex_date}

@router.get("/api/twstock/latest/{stock_code}")
async def get_latest_stock_data(stock_code: str):
    twse_url = "https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL"
    tpex_url = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_quotes"

    try:
        response = await http_client.get(twse_url)
        response.raise_for_status()  # Raise an exception for bad status codes
        data = response.json()
        for item in data:
            if item.get("Code") and item.get("Code").strip() == stock_code.strip():
                closing_price_str = item.get("ClosingPrice", "0")
                if closing_price_str in ["--", "---", "----", ""]:
                    closing_price = 0.0
                else:
                    try:
                        closing_price = float(closing_price_str.replace(",", ""))
                    except (ValueError, TypeError):
                        closing_price = 0.0

                trade_volume_str = item.get("TradeVolume", "0")
                try:
                    trade_volume = round(int(trade_volume_str.replace(",", "")) / 1000)
                except (ValueError, TypeError):
                    trade_volume = 0

                return {"closing_price": closing_price, "trade_volume": trade_volume}
    except httpx.RequestError as e:
        print(f"Error fetching from TWSE: {e}")
    except (ValueError, AttributeError) as e:  # Catches JSON decoding errors
        print(f"Error processing JSON from TWSE: {e}")

    try:
        response = await http_client.get(tpex_url)
        response.raise_for_status()
        data = response.json()
        for item in data:
            if (
                item.get("SecuritiesCompanyCode")
                and item.get("SecuritiesCompanyCode").strip() == stock_code.strip()
            ):
                closing_price_str = item.get("Close", "0")
                if closing_price_str in ["--", "---", "----", ""]:
                    closing_price = 0.0
                else:
                    try:
                        closing_price = float(closing_price_str.replace(",", ""))
                    except (ValueError, TypeError):
                        closing_price = 0.0

                trade_volume_str = item.get("TradingShares", "0")
                try:
                    trade_volume = round(int(trade_volume_str.replace(",", "")) / 1000)
                except (ValueError, TypeError):
                    trade_volume = 0

                return {"closing_price": closing_price, "trade_volume": trade_volume}
    except httpx.RequestError as e:
        print(f"Error fetching from TPEX: {e}")
    except (ValueError, AttributeError) as e:
        print(f"Error processing JSON from TPEX: {e}")

    raise HTTPException(status_code=404, detail="Stock not found")

@router.post("/api/twstock/stock_info_batch", response_model=List[TWStockSchema])
async def get_stock_info_batch(request: StockCodeList, db: Session = Depends(get_db)):
    stock_codes = [code.strip() for code in request.stock_codes]
    if not stock_codes:
        return []

    # 1. Check local DB first
    stocks_in_db = db.query(TWStock).filter(TWStock.stock_code.in_(stock_codes)).all()
    found_stocks = {stock.stock_code: stock for stock in stocks_in_db}
    missing_codes = [code for code in stock_codes if code not in found_stocks]

    if missing_codes:
        # 2. Check TWSE API
        try:
            twse_url = "https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL"
            response = await http_client.get(twse_url)
            response.raise_for_status()
            data = response.json()
            for item in data:
                code = item.get("Code", "").strip()
                if code in missing_codes:
                    new_stock = TWStock(
                        stock_code=code,
                        stock_name=item.get("Name", "").strip(),
                        trade_market="TWSE",
                        trade_date="",
                        closing_price="0",
                        trade_volume=0,
                        trade_type="up",
                    )
                    db.add(new_stock)
                    found_stocks[code] = new_stock
                    missing_codes.remove(code)
            db.commit()
            for code in stock_codes:
                if code in found_stocks and found_stocks[code] not in stocks_in_db:
                    db.refresh(found_stocks[code])
        except Exception as e:
            print(f"An error occurred during TWSE processing in bulk. Error: {e}")

    if missing_codes:
        # 3. Check TPEX API
        try:
            tpex_url = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_quotes"
            response = await http_client.get(tpex_url)
            response.raise_for_status()
            data = response.json()
            for item in data:
                code = item.get("SecuritiesCompanyCode", "").strip()
                if code in missing_codes:
                    new_stock = TWStock(
                        stock_code=code,
                        stock_name=item.get("CompanyName", "").strip(),
                        trade_market="TPEX",
                        trade_date="",
                        closing_price="0",
                        trade_volume=0,
                        trade_type="up",
                    )
                    db.add(new_stock)
                    found_stocks[code] = new_stock
                    missing_codes.remove(code)
            db.commit()
            for code in stock_codes:
                if code in found_stocks and found_stocks[code] not in stocks_in_db:
                    db.refresh(found_stocks[code])
        except Exception as e:
            print(f"An error occurred during TPEX processing in bulk. Error: {e}")

    return [found_stocks[code] for code in stock_codes if code in found_stocks]

@router.get("/api/twstock/stock_info/{stock_code}", response_model=TWStockSchema)
async def get_stock_info(stock_code: str, db: Session = Depends(get_db)):
    # 1. Check local DB first
    stock = db.query(TWStock).filter(TWStock.stock_code == stock_code).first()
    if stock:
        return stock

    # 2. If not in DB, check TWSE API
    try:
        twse_url = "https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY_ALL"
        response = await http_client.get(twse_url)
        response.raise_for_status()
        data = response.json()
        for item in data:
            if item.get("Code") and item.get("Code").strip() == stock_code.strip():
                # Found in TWSE
                new_stock = TWStock(
                    stock_code=item.get("Code").strip(),
                    stock_name=item.get("Name").strip(),
                    trade_market="TWSE",
                    trade_date="",
                    closing_price="0",
                    trade_volume=0,
                    trade_type="up",
                )
                db.add(new_stock)
                db.commit()
                db.refresh(new_stock)
                return new_stock
    except httpx.RequestError as e:
        print(
            f"Warning: Could not fetch from TWSE API while searching for {stock_code}. Error: {e}"
        )
    except Exception as e:
        print(f"An error occurred during TWSE processing for {stock_code}. Error: {e}")

    # 3. If not in TPEX, check TPEX API
    try:
        tpex_url = "https://www.tpex.org.tw/openapi/v1/tpex_mainboard_quotes"
        response = await http_client.get(tpex_url)
        response.raise_for_status()
        data = response.json()
        for item in data:
            if (
                item.get("SecuritiesCompanyCode")
                and item.get("SecuritiesCompanyCode").strip() == stock_code.strip()
            ):
                # Found in TPEX
                new_stock = TWStock(
                    stock_code=item.get("SecuritiesCompanyCode").strip(),
                    stock_name=item.get("CompanyName").strip(),
                    trade_market="TPEX",
                    trade_date="",
                    closing_price="0",
                    trade_volume=0,
                    trade_type="up",
                )
                db.add(new_stock)
                db.commit()
                db.refresh(new_stock)
                return new_stock
    except httpx.RequestError as e:
        print(
            f"Warning: Could not fetch from TPEX API while searching for {stock_code}. Error: {e}"
        )
    except Exception as e:
        print(f"An error occurred during TPEX processing for {stock_code}. Error: {e}")

    # 4. If not found anywhere, raise 404
    raise HTTPException(
        status_code=404, detail="Stock not found in local DB or external APIs"
    )

@router.get("/api/twstock/realtime/{stock_id}")
async def get_twstock_realtime(stock_id: str):
    """
    Acts as a proxy to fetch real-time stock data from the Taiwan Stock MIS to bypass frontend CORS restrictions.
    """
    # 上市即時價格
    # https://mis.twse.com.tw/stock/api/getStockInfo.jsp?json=1&delay=0&ex_ch=tse_2330.tw
    # 上櫃即時價格
    # https://mis.twse.com.tw/stock/api/getStockInfo.jsp?json=1&delay=0&ex_ch=otc_8069.tw
    twse_real_url = f"https://mis.twse.com.tw/stock/api/getStockInfo.jsp?json=1&delay=0&ex_ch={stock_id}"
    tpex_real_url = f"https://mis.tpex.org.tw/stock/api/getStockInfo.jsp?json=1&delay=0&ex_ch={stock_id}"
    try:
        response = await http_client.get(twse_real_url)
        if response.status_code == 200:
            return response.json()
        else:
            response = await http_client.get(tpex_real_url)
            if response.status_code == 200:
                return response.json()
            else:
                raise HTTPException(
                    status_code=502,
                    detail=f"Error fetching data from TWSE/TPEx MIS API for stock {stock_id}",
                )
    except httpx.RequestError as e:
        raise HTTPException(
            status_code=502, detail=f"Error fetching data from TWSE MIS API: {e}"
        )
    except ValueError:  # Catches JSON decoding errors
        raise HTTPException(
            status_code=500, detail="Error decoding JSON from TWSE MIS API"
        )

@router.get("/api/twstock_predict2_history_dates")
async def get_twstock_predict2_history_dates():
    dirs_to_check = [Path("static/assets/twstock/ranklist_predict")]
    dates = set()
    for d in dirs_to_check:
        if not d.is_dir():
            continue
        for f in d.iterdir():
            if f.is_file() and f.name.endswith(".json"):
                target_date = None
                if "_predict2_" in f.name:
                    parts = f.name.replace(".json", "").split("_predict2_")
                    target_date = parts[-1]
                elif f.name.startswith("predict2_cache_"):
                    parts = f.name.replace(".json", "").split("_")
                    target_date = parts[-1]

                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predicta_history_dates")
async def get_twstock_predicta_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if (
                f.is_file()
                and f.name.startswith("predicta_")
                and f.name.endswith(".json")
            ):
                target_date = f.name.replace("predicta_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predicta_history/{target_date}")
async def get_twstock_predicta_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []

    if predict_dir.is_dir():
        target_file = predict_dir / f"predicta_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append(
                        {
                            "source_list": "Predict A",
                            "date": target_date,
                            "predictions": data,
                        }
                    )
                except Exception as e:
                    print(f"Error reading predicta file {target_file.name}: {e}")
    return results

@router.get("/api/twstock_predictb_history_dates")
async def get_twstock_predictb_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if (
                f.is_file()
                and f.name.startswith("predictb_")
                and f.name.endswith(".json")
            ):
                target_date = f.name.replace("predictb_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predictb_history/{target_date}")
async def get_twstock_predictb_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []

    if predict_dir.is_dir():
        target_file = predict_dir / f"predictb_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append(
                        {
                            "source_list": "Predict B",
                            "date": target_date,
                            "predictions": data,
                        }
                    )
                except Exception as e:
                    print(f"Error reading predictb file {target_file.name}: {e}")
    return results

@router.get("/api/twstock_predictc_history_dates")
async def get_twstock_predictc_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if (
                f.is_file()
                and f.name.startswith("predictc_")
                and f.name.endswith(".json")
            ):
                target_date = f.name.replace("predictc_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predictc_history/{target_date}")
async def get_twstock_predictc_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []

    if predict_dir.is_dir():
        target_file = predict_dir / f"predictc_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append(
                        {
                            "source_list": "Predict C",
                            "date": target_date,
                            "predictions": data,
                        }
                    )
                except Exception as e:
                    print(f"Error reading predictc file {target_file.name}: {e}")
    return results

@router.get("/api/twstock_predictd_history_dates")
async def get_twstock_predictd_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if (
                f.is_file()
                and f.name.startswith("predictd_")
                and f.name.endswith(".json")
            ):
                target_date = f.name.replace("predictd_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predictd_history/{target_date}")
async def get_twstock_predictd_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []

    if predict_dir.is_dir():
        target_file = predict_dir / f"predictd_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append(
                        {
                            "source_list": "Predict D",
                            "date": target_date,
                            "predictions": data,
                        }
                    )
                except Exception as e:
                    print(f"Error reading predictd file {target_file.name}: {e}")
    return results

@router.get("/api/twstock_predicte_history_dates")
async def get_twstock_predicte_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if (
                f.is_file()
                and f.name.startswith("predicte_")
                and f.name.endswith(".json")
            ):
                target_date = f.name.replace("predicte_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predicte_history/{target_date}")
async def get_twstock_predicte_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []

    if predict_dir.is_dir():
        target_file = predict_dir / f"predicte_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append(
                        {
                            "source_list": "Predict E",
                            "date": target_date,
                            "predictions": data,
                        }
                    )
                except Exception as e:
                    print(f"Error reading predicte file {target_file.name}: {e}")
    return results

@router.get("/api/twstock_predictf_history_dates")
async def get_twstock_predictf_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if (
                f.is_file()
                and f.name.startswith("predictf_")
                and f.name.endswith(".json")
            ):
                target_date = f.name.replace("predictf_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predictf_history/{target_date}")
async def get_twstock_predictf_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []

    if predict_dir.is_dir():
        target_file = predict_dir / f"predictf_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append(
                        {
                            "source_list": "Predict F",
                            "date": target_date,
                            "predictions": data,
                        }
                    )
                except Exception as e:
                    print(f"Error reading predictf file {target_file.name}: {e}")
    return results

@router.get("/api/twstock_predictg_history_dates")
async def get_twstock_predictg_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if (
                f.is_file()
                and f.name.startswith("predictg_")
                and f.name.endswith(".json")
            ):
                target_date = f.name.replace("predictg_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predictg_history/{target_date}")
async def get_twstock_predictg_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []

    if predict_dir.is_dir():
        target_file = predict_dir / f"predictg_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append(
                        {
                            "source_list": "Predict G",
                            "date": target_date,
                            "predictions": data,
                        }
                    )
                except Exception as e:
                    print(f"Error reading predictg file {target_file.name}: {e}")
    return results

@router.get("/api/twstock_predicth_history_dates")
async def get_twstock_predicth_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if (
                f.is_file()
                and f.name.startswith("predicth_")
                and f.name.endswith(".json")
            ):
                target_date = f.name.replace("predicth_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predicth_history/{target_date}")
async def get_twstock_predicth_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []

    if predict_dir.is_dir():
        target_file = predict_dir / f"predicth_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append(
                        {
                            "source_list": "Predict H",
                            "date": target_date,
                            "predictions": data,
                        }
                    )
                except Exception as e:
                    print(f"Error reading predicth file {target_file.name}: {e}")
    return results

@router.get("/api/twstock_predicti_history_dates")
async def get_twstock_predicti_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if (
                f.is_file()
                and f.name.startswith("predicti_")
                and f.name.endswith(".json")
            ):
                target_date = f.name.replace("predicti_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predicti_history/{target_date}")
async def get_twstock_predicti_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []

    if predict_dir.is_dir():
        target_file = predict_dir / f"predicti_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append(
                        {
                            "source_list": "Predict I",
                            "date": target_date,
                            "predictions": data,
                        }
                    )
                except Exception as e:
                    print(f"Error reading predicti file {target_file.name}: {e}")
    return results

@router.get("/api/twstock_predictj_history_dates")
async def get_twstock_predictj_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if (
                f.is_file()
                and f.name.startswith("predictj_")
                and f.name.endswith(".json")
            ):
                target_date = f.name.replace("predictj_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predictj_history/{target_date}")
async def get_twstock_predictj_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []

    if predict_dir.is_dir():
        target_file = predict_dir / f"predictj_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append(
                        {
                            "source_list": "Predict J",
                            "date": target_date,
                            "predictions": data,
                        }
                    )
                except Exception as e:
                    print(f"Error reading predictj file {target_file.name}: {e}")
    return results

@router.get("/api/twstock_predictk_history_dates")
async def get_twstock_predictk_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if (
                f.is_file()
                and f.name.startswith("predictk_")
                and f.name.endswith(".json")
            ):
                target_date = f.name.replace("predictk_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predictk_history/{target_date}")
async def get_twstock_predictk_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []

    if predict_dir.is_dir():
        target_file = predict_dir / f"predictk_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append(
                        {
                            "source_list": "Predict K",
                            "date": target_date,
                            "predictions": data,
                        }
                    )
                except Exception as e:
                    print(f"Error reading predictk file {target_file.name}: {e}")
    return results
@router.get("/api/twstock_predict2_history/{target_date}")
async def get_twstock_predict2_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    dirs_to_check = [Path("static/assets/twstock/ranklist_predict")]

    results = []
    for d in dirs_to_check:
        if not d.is_dir():
            continue
        for f in d.iterdir():
            if f.is_file() and f.name.endswith(f"_{target_compact}.json"):
                base_name = None
                if "_predict2_" in f.name:
                    base_short = f.name.replace(f"_{target_compact}.json", "").split(
                        "_predict2_"
                    )[0]
                    base_name = (
                        f"twstock_{base_short}"
                        if not base_short.startswith("twstock_")
                        else base_short
                    )
                elif f.name.startswith("predict2_cache_"):
                    base_name = f.name.replace("predict2_cache_", "").replace(
                        f"_{target_compact}.json", ""
                    )

                if base_name:
                    with open(f, "r") as json_file:
                        try:
                            data = json.load(json_file)
                            results.append(
                                {
                                    "source_list": base_name,
                                    "date": data.get("date", target_date),
                                    "predictions": data.get("predictions", []),
                                }
                            )
                        except Exception as e:
                            print(f"Error reading cache file {f.name}: {e}")

    if not results:
        raise HTTPException(status_code=404, detail="History not found")

    results.sort(key=lambda x: x["source_list"], reverse=True)
    return results

@router.get("/api/twstock_predict2/{filename}")
async def get_twstock_predict2(filename: str):
    import json
    import yfinance as yf
    import pandas as pd
    import logging
    from datetime import date, timedelta

    if filename.startswith("twstock_vol_"):
        file_path = Path("static/assets/twstock/ranklist") / filename
        cache_dir = Path("static/assets/twstock/ranklist_predict")
    else:
        file_path = Path("static/assets/twstock/ranklist") / filename
        cache_dir = Path("static/assets/twstock/ranklist_predict")

    cache_dir.mkdir(parents=True, exist_ok=True)

    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    holidays = await get_holidays()

    current_date = date.today()
    next_day = current_date + timedelta(days=1)
    while True:
        if next_day.weekday() < 5 and next_day not in holidays:
            break
        next_day += timedelta(days=1)

    base_filename = filename.replace(".json", "")
    base_short = (
        base_filename.replace("twstock_", "")
        if base_filename.startswith("twstock_")
        else base_filename
    )
    target_date_compact = next_day.strftime("%Y%m%d")
    cache_filename = f"{base_short}_predict2_{target_date_compact}.json"
    cache_path = cache_dir / cache_filename
    target_date_str = next_day.isoformat()

    if cache_path.is_file():
        try:
            with open(cache_path, "r") as f:
                cached_data = json.load(f)
            if cached_data.get("date") == target_date_str:
                return {
                    "date": target_date_str,
                    "predictions": cached_data.get("predictions", []),
                }
        except Exception:
            pass

    with open(file_path, "r") as f:
        stock_ids = json.load(f)

    stock_ids = stock_ids[:300]

    tickers = [f"{sid}.TW" for sid in stock_ids] + [f"{sid}.TWO" for sid in stock_ids]

    logging.getLogger("yfinance").setLevel(logging.CRITICAL)

    data = yf.download(tickers, period="1mo", progress=False, threads=True)

    results = []
    if "Close" in data and "Volume" in data:
        close_data = data["Close"]
        volume_data = data["Volume"]
        for sid in stock_ids:
            ticker_tw = f"{sid}.TW"
            ticker_two = f"{sid}.TWO"
            valid_ticker = None

            if ticker_tw in close_data and not close_data[ticker_tw].dropna().empty:
                valid_ticker = ticker_tw
            elif ticker_two in close_data and not close_data[ticker_two].dropna().empty:
                valid_ticker = ticker_two

            if valid_ticker:
                closes = close_data[valid_ticker].dropna()
                volumes = volume_data[valid_ticker].dropna()
                df = pd.DataFrame({"Close": closes, "Volume": volumes}).dropna()

                # Need at least 14 days: 10 days for avg volume + 3 days to check + 1 day for prior close of the 3 days
                if len(df) >= 14:
                    df = df.tail(14)

                    valid_cond = True
                    total_rise = 0.0
                    for i in [11, 12, 13]:
                        prev_close = df["Close"].iloc[i - 1]
                        curr_close = df["Close"].iloc[i]

                        if prev_close <= 0:
                            valid_cond = False
                            break

                        rise = (curr_close - prev_close) / prev_close
                        if rise <= 0 or rise > 0.036:
                            valid_cond = False
                            break

                        # Volume not expand to more than 2 times of last 10 days average
                        # calculate average of 10 days before the current day
                        avg_vol = df["Volume"].iloc[i - 10 : i].mean()
                        if avg_vol <= 0 or df["Volume"].iloc[i] > 2 * avg_vol:
                            valid_cond = False
                            break

                        total_rise += rise

                    if valid_cond:
                        # use total rise across 3 days as score
                        results.append(
                            {
                                "stock_id": sid,
                                "score": total_rise,
                                "current_price": float(df["Close"].iloc[-1]),
                            }
                        )

    top_12 = sorted(results, key=lambda x: x["score"], reverse=True)[:12]

    try:
        with open(cache_path, "w") as f:
            json.dump({"date": target_date_str, "predictions": top_12}, f)
    except Exception as e:
        print(f"Error saving prediction cache: {e}")

    return {"date": target_date_str, "predictions": top_12}

@router.get("/api/twstock/mytwstocklist")
async def get_mytwstocklist(current_user: User = Depends(get_current_user)):
    file_path = "static/assets/twstock/mylist/mytwstocklist.json"
    if not os.path.exists(file_path):
        return []
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/twstock/mytwstocklist")
async def update_mytwstocklist(
    payload: MyTWStockListUpdate, current_user: User = Depends(get_current_user)
):
    file_path = "static/assets/twstock/mylist/mytwstocklist.json"
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(payload.stock_list, f, ensure_ascii=False, indent=4)
        return {"message": "Success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

class CreateMemoChannelRequest(BaseModel):
    channel_name: str


def _resolve_memo_dir(channel_name: str) -> str:
    clean_name = (channel_name or "").strip()
    if (
        not clean_name
        or "/" in clean_name
        or "\\" in clean_name
        or ".." in clean_name
        or clean_name in (".", "..")
    ):
        raise HTTPException(status_code=400, detail="無效的頻道名稱")
    if clean_name == "財富汪得福":
        return os.path.join("static", "assets", "twstock", "memo1")
    return os.path.join("static", "assets", "twstock_memos", clean_name)


@router.get("/api/twstock_memos")
async def list_memo_channels(current_user: User = Depends(get_current_user)):
    channels = ["財富汪得福"]
    base_dir = os.path.join("static", "assets", "twstock_memos")
    if os.path.isdir(base_dir):
        extra = sorted(
            name
            for name in os.listdir(base_dir)
            if os.path.isdir(os.path.join(base_dir, name)) and name != "財富汪得福"
        )
        channels.extend(extra)
    return {"channels": channels}


@router.post("/api/twstock_memos/channels")
async def create_memo_channel(
    payload: CreateMemoChannelRequest,
    current_user: User = Depends(get_current_user),
):
    channel_name = (payload.channel_name or "").strip()
    if not channel_name:
        raise HTTPException(status_code=400, detail="頻道名稱不可為空")
    memo_dir = _resolve_memo_dir(channel_name)
    if channel_name == "財富汪得福" or os.path.exists(memo_dir):
        raise HTTPException(status_code=400, detail="此頻道已存在")
    os.makedirs(memo_dir, exist_ok=True)
    result = await list_memo_channels(current_user=current_user)
    return {"channel": channel_name, "channels": result["channels"]}


@router.get("/api/twstock_memos/{channel_name}/content")
async def get_podcast_memo_content(
    channel_name: str,
    filename: str,
    current_user: User = Depends(get_current_user),
):
    memo_dir = _resolve_memo_dir(channel_name)
    safe_name = Path(filename or "").name
    if not safe_name or safe_name != filename or not safe_name.endswith((".md", ".json")):
        raise HTTPException(status_code=400, detail="無效的檔案名稱")
    file_path = os.path.join(memo_dir, safe_name)
    if not os.path.isfile(file_path):
        raise HTTPException(status_code=404, detail="找不到摘要檔案")
    with open(file_path, "r", encoding="utf-8") as f:
        raw_text = f.read()
    if safe_name.lower().endswith(".json"):
        try:
            return json.loads(raw_text)
        except Exception:
            return PlainTextResponse(raw_text)
    return PlainTextResponse(raw_text)


@router.get("/api/twstock_memos/{channel_name}")
async def get_podcast_memos(
    channel_name: str, current_user: User = Depends(get_current_user)
):
    memo_dir = _resolve_memo_dir(channel_name)
    if not os.path.exists(memo_dir):
        raise HTTPException(status_code=404, detail="Channel not found")

    files = []
    for filename in os.listdir(memo_dir):
        if filename.endswith((".md", ".json")):
            files.append(filename)

    files.sort(reverse=True)
    return {"files": files}


@router.post("/api/twstock_memos/{channel_name}/import")
async def import_podcast_memo(
    channel_name: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    memo_dir = _resolve_memo_dir(channel_name)
    os.makedirs(memo_dir, exist_ok=True)

    raw_name = Path(file.filename or "").name.strip()
    if not raw_name:
        raw_name = f"{datetime.now().strftime('%Y-%m-%d')}_summary.json"
    if not raw_name.lower().endswith(".json"):
        raise HTTPException(status_code=400, detail="請上傳 .json 格式的摘要檔案")

    try:
        raw_bytes = await file.read()
        parsed = json.loads(raw_bytes.decode("utf-8"))
    except Exception:
        raise HTTPException(status_code=400, detail="檔案必須為有效的 UTF-8 JSON 格式")

    target_path = os.path.join(memo_dir, raw_name)
    with open(target_path, "w", encoding="utf-8") as f:
        json.dump(parsed, f, ensure_ascii=False, indent=2)

    return {"filename": raw_name}

@router.get("/api/twstock_uplimit_files")
async def get_twstock_uplimit_files():
    uplimit_dir = Path("static/assets/twstock/mylist/uplimit")
    if not uplimit_dir.is_dir():
        return []
    files = [
        f.name
        for f in uplimit_dir.iterdir()
        if f.is_file()
        and f.name.endswith(".json")
        and f.name.startswith("twstocklist_uplimit_")
    ]
    return sorted(files, reverse=True)

@router.get("/api/twstock_1dayup_files")
async def get_twstock_1dayup_files():
    dir_path = Path("static/assets/twstock/mylist/1dayup")
    if not dir_path.is_dir():
        return []
    files = [
        f.name
        for f in dir_path.iterdir()
        if f.is_file()
        and f.name.endswith(".json")
        and f.name.startswith("twstocklist_1dayup_")
    ]
    return sorted(files, reverse=True)

@router.get("/api/twstock_2dayup_files")
async def get_twstock_2dayup_files():
    dir_path = Path("static/assets/twstock/mylist/2dayup")
    if not dir_path.is_dir():
        return []
    files = [
        f.name
        for f in dir_path.iterdir()
        if f.is_file()
        and f.name.endswith(".json")
        and f.name.startswith("twstocklist_2dayup_")
    ]
    return sorted(files, reverse=True)

@router.get("/api/twstock_3dayup_files")
async def get_twstock_3dayup_files():
    dir_path = Path("static/assets/twstock/mylist/3dayup")
    if not dir_path.is_dir():
        return []
    files = [
        f.name
        for f in dir_path.iterdir()
        if f.is_file()
        and f.name.endswith(".json")
        and f.name.startswith("twstocklist_3dayup_")
    ]
    return sorted(files, reverse=True)

@router.get("/api/twstock_5dayup_files")
async def get_twstock_5dayup_files():
    dir_path = Path("static/assets/twstock/mylist/5dayup")
    if not dir_path.is_dir():
        return []
    files = [
        f.name
        for f in dir_path.iterdir()
        if f.is_file()
        and f.name.endswith(".json")
        and f.name.startswith("twstocklist_5dayup_")
    ]
    return sorted(files, reverse=True)

@router.get("/api/twstock_1daydown_files")
async def get_twstock_1daydown_files():
    dir_path = Path("static/assets/twstock/mylist/1daydown")
    if not dir_path.is_dir():
        return []
    files = [
        f.name
        for f in dir_path.iterdir()
        if f.is_file()
        and f.name.endswith(".json")
        and f.name.startswith("twstocklist_1daydown_")
    ]
    return sorted(files, reverse=True)

@router.get("/api/twstock_2daydown_files")
async def get_twstock_2daydown_files():
    dir_path = Path("static/assets/twstock/mylist/2daydown")
    if not dir_path.is_dir():
        return []
    files = [
        f.name
        for f in dir_path.iterdir()
        if f.is_file()
        and f.name.endswith(".json")
        and f.name.startswith("twstocklist_2daydown_")
    ]
    return sorted(files, reverse=True)

@router.get("/api/twstock_3daydown_files")
async def get_twstock_3daydown_files():
    dir_path = Path("static/assets/twstock/mylist/3daydown")
    if not dir_path.is_dir():
        return []
    files = [
        f.name
        for f in dir_path.iterdir()
        if f.is_file()
        and f.name.endswith(".json")
        and f.name.startswith("twstocklist_3daydown_")
    ]
    return sorted(files, reverse=True)

@router.get("/api/twstock_5daydown_files")
async def get_twstock_5daydown_files():
    dir_path = Path("static/assets/twstock/mylist/5daydown")
    if not dir_path.is_dir():
        return []
    files = [
        f.name
        for f in dir_path.iterdir()
        if f.is_file()
        and f.name.endswith(".json")
        and f.name.startswith("twstocklist_5daydown_")
    ]
    return sorted(files, reverse=True)

@router.get("/api/twstock_predictl_history_dates")
async def get_twstock_predictl_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if (
                f.is_file()
                and f.name.startswith("predictl_")
                and f.name.endswith(".json")
            ):
                target_date = f.name.replace("predictl_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    formatted_date = (
                        f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}"
                    )
                    dates.add(formatted_date)
    return sorted(list(dates), reverse=True)

@router.get("/api/twstock_predictl_history/{target_date}")
async def get_twstock_predictl_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []

    if predict_dir.is_dir():
        target_file = predict_dir / f"predictl_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append(
                        {
                            "source_list": "Predict L",
                            "date": target_date,
                            "predictions": data,
                        }
                    )
                except Exception as e:
                    print(f"Error reading predictl file {target_file.name}: {e}")
    return results


@router.get("/api/twstock_predictm_history_dates")
async def get_twstock_predictm_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if f.is_file() and f.name.startswith("predictm_") and f.name.endswith(".json"):
                target_date = f.name.replace("predictm_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    dates.add(f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}")
    return sorted(list(dates), reverse=True)


@router.get("/api/twstock_predictm_history/{target_date}")
async def get_twstock_predictm_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []
    if predict_dir.is_dir():
        target_file = predict_dir / f"predictm_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append({"source_list": "Predict M", "date": target_date, "predictions": data})
                except Exception as e:
                    print(f"Error reading predictm file {target_file.name}: {e}")
    return results


@router.get("/api/twstock_predictn_history_dates")
async def get_twstock_predictn_history_dates():
    predict_dir = Path("static/assets/twstock/trandata_predict")
    dates = set()
    if predict_dir.is_dir():
        for f in predict_dir.iterdir():
            if f.is_file() and f.name.startswith("predictn_") and f.name.endswith(".json"):
                target_date = f.name.replace("predictn_", "").replace(".json", "")
                if target_date and len(target_date) == 8 and target_date.isdigit():
                    dates.add(f"{target_date[:4]}-{target_date[4:6]}-{target_date[6:]}")
    return sorted(list(dates), reverse=True)


@router.get("/api/twstock_predictn_history/{target_date}")
async def get_twstock_predictn_history(target_date: str):
    import json

    target_compact = target_date.replace("-", "")
    predict_dir = Path("static/assets/twstock/trandata_predict")
    results = []
    if predict_dir.is_dir():
        target_file = predict_dir / f"predictn_{target_compact}.json"
        if target_file.is_file():
            with open(target_file, "r") as json_file:
                try:
                    data = json.load(json_file)
                    results.append({"source_list": "Predict N", "date": target_date, "predictions": data})
                except Exception as e:
                    print(f"Error reading predictn file {target_file.name}: {e}")
    return results


@router.get("/api/twstock/predict_detail/{predict_key}/{target_date}")
async def get_twstock_predict_detail(
    predict_key: str,
    target_date: str,
    db: Session = Depends(get_db),
):
    key = predict_key.strip().lower()
    if key not in set("abcdefghijklmn"):
        raise HTTPException(status_code=400, detail="Invalid predict key")

    target_compact = target_date.replace("-", "").strip()
    predict_file = Path("static/assets/twstock/trandata_predict") / f"predict{key}_{target_compact}.json"
    if not predict_file.is_file():
        return {"signal_date": target_date, "stocks": []}

    try:
        with open(predict_file, "r", encoding="utf-8") as f:
            stock_codes = [str(c).strip() for c in json.load(f) if str(c).strip()]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read predict file: {e}")

    if not stock_codes:
        return {"signal_date": target_date, "stocks": []}

    # Reuse existing batch info lookup (populates TWStock table if missing)
    stock_infos = await get_stock_info_batch(StockCodeList(stock_codes=stock_codes), db)
    info_map = {s.stock_code: s for s in stock_infos}

    # Find the signal's actual trade_date (latest trade_date < target_compact, fallback <= target_compact)
    signal_row = (
        db.query(StockTransactionData.trade_date)
        .filter(StockTransactionData.trade_date < target_compact)
        .order_by(StockTransactionData.trade_date.desc())
        .first()
    )
    if not signal_row:
        signal_row = (
            db.query(StockTransactionData.trade_date)
            .filter(StockTransactionData.trade_date <= target_compact)
            .order_by(StockTransactionData.trade_date.desc())
            .first()
        )

    dailydata_dir = Path("static/assets/twstock/dailydata")
    signal_date_compact = signal_row[0] if signal_row else None
    if not signal_date_compact and dailydata_dir.is_dir():
        cand_dates = []
        for f in dailydata_dir.iterdir():
            if f.is_file() and f.name.startswith("STOCK_DAY_ALL_") and f.name.endswith(".json"):
                d = f.name.replace("STOCK_DAY_ALL_", "").replace(".json", "")
                if len(d) == 8 and d.isdigit() and d < target_compact:
                    cand_dates.append(d)
        if cand_dates:
            signal_date_compact = max(cand_dates)

    if not signal_date_compact:
        signal_date_compact = target_compact

    signal_date_formatted = (
        f"{signal_date_compact[:4]}-{signal_date_compact[4:6]}-{signal_date_compact[6:]}"
        if len(signal_date_compact) == 8 and signal_date_compact.isdigit()
        else target_date
    )

    tx_rows = (
        db.query(StockTransactionData)
        .filter(
            StockTransactionData.stock_code.in_(stock_codes),
            StockTransactionData.trade_date == signal_date_compact,
        )
        .all()
    )
    tx_map = {
        r.stock_code: {
            "closing_price": float(r.close_price) if r.close_price is not None else "N/A",
            "trade_volume": int(r.volume) if r.volume is not None else 0,
        }
        for r in tx_rows
    }

    # Fallback to dailydata JSON files for any stocks missing from DB (e.g. older dates or rotated-out stocks)
    missing_tx_codes = [c for c in stock_codes if c not in tx_map]
    if missing_tx_codes and dailydata_dir.is_dir():
        def _safe_float(val):
            try:
                s = str(val).replace(",", "").strip()
                return float(s) if s not in ("", "--", "----", "---", "None") else "N/A"
            except Exception:
                return "N/A"

        def _safe_vol_lots(val):
            try:
                s = str(val).replace(",", "").strip()
                return round(int(float(s)) / 1000) if s not in ("", "--", "----", "---", "None") else 0
            except Exception:
                return 0

        missing_set = set(missing_tx_codes)
        twse_file = dailydata_dir / f"STOCK_DAY_ALL_{signal_date_compact}.json"
        if twse_file.is_file():
            try:
                with open(twse_file, "r", encoding="utf-8") as f:
                    for item in json.load(f):
                        code = str(item.get("Code", "")).strip()
                        if code in missing_set:
                            tx_map[code] = {
                                "closing_price": _safe_float(item.get("ClosingPrice")),
                                "trade_volume": _safe_vol_lots(item.get("TradeVolume")),
                            }
            except Exception as e:
                print(f"Fallback read error {twse_file}: {e}")

        tpex_file = dailydata_dir / f"tpex_mainboard_daily_close_quotes_{signal_date_compact}.json"
        if tpex_file.is_file():
            try:
                with open(tpex_file, "r", encoding="utf-8") as f:
                    for item in json.load(f):
                        code = str(item.get("SecuritiesCompanyCode", "")).strip()
                        if code in missing_set and code not in tx_map:
                            tx_map[code] = {
                                "closing_price": _safe_float(item.get("Close")),
                                "trade_volume": _safe_vol_lots(item.get("TradingShares")),
                            }
            except Exception as e:
                print(f"Fallback read error {tpex_file}: {e}")

    all_tx_rows = (
        db.query(StockTransactionData)
        .filter(StockTransactionData.stock_code.in_(stock_codes))
        .order_by(StockTransactionData.trade_date.asc())
        .all()
    )
    tx_by_code: dict[str, list[StockTransactionData]] = {}
    for r in all_tx_rows:
        tx_by_code.setdefault(r.stock_code, []).append(r)

    stocks = []
    for code in stock_codes:
        info = info_map.get(code)
        tx = tx_map.get(code)
        ma_trend, ma_tone, signals = _compute_stock_status(tx_by_code.get(code, []))
        stocks.append({
            "stock_code": code,
            "stock_name": info.stock_name if info else "",
            "trade_market": info.trade_market if info else "TWSE",
            "closing_price": tx["closing_price"] if tx else "N/A",
            "trade_volume": tx["trade_volume"] if tx else 0,
            "ma_trend": ma_trend,
            "ma_tone": ma_tone,
            "signals": signals,
        })

    return {"signal_date": signal_date_formatted, "stocks": stocks}


_ALLOWED_RANK_FOLDERS = {
    "trrate", "volume", "uplimit",
    "1dayup", "2dayup", "3dayup", "5dayup",
    "1daydown", "2daydown", "3daydown", "5daydown",
}


def _compute_stock_status(records: list[StockTransactionData]) -> tuple[str, str, list[dict]]:
    """Return (ma_trend, ma_tone, signals) from chronological StockTransactionData records."""
    if not records:
        return "無資料", "neutral", []

    closes = [float(r.close_price) for r in records if r.close_price is not None]
    vols = [float(r.volume) for r in records if r.volume is not None]
    if len(closes) < 2:
        return "資料不足", "neutral", []

    today = records[-1]
    yest = records[-2]
    t_close = float(today.close_price)
    y_close = float(yest.close_price)

    # 1. MA Trend
    ma_trend = "盤整"
    ma_tone = "neutral"
    if len(closes) >= 20:
        ma5 = sum(closes[-5:]) / 5
        ma10 = sum(closes[-10:]) / 10
        ma20 = sum(closes[-20:]) / 20
        if ma5 > ma10 > ma20 and t_close > ma20:
            ma_trend, ma_tone = "多頭排列", "bull"
        elif ma5 < ma10 < ma20 and t_close < ma20:
            ma_trend, ma_tone = "空頭排列", "bear"
        elif t_close > ma20:
            ma_trend, ma_tone = "站上月線", "bull-soft"
        elif t_close < ma20:
            ma_trend, ma_tone = "跌破月線", "bear-soft"

    # 2. Concise Technical Signals (max 3)
    signals: list[dict] = []

    # Consecutive up/down days
    if len(closes) >= 4:
        if closes[-1] > closes[-2] > closes[-3] > closes[-4]:
            signals.append({"label": "連3漲", "tone": "bull"})
        elif closes[-1] < closes[-2] < closes[-3] < closes[-4]:
            signals.append({"label": "連3跌", "tone": "bear"})

    # 20-day high/low breakout
    if len(closes) >= 20:
        past_19_closes = closes[-20:-1]
        if t_close > max(past_19_closes):
            signals.append({"label": "創20日高", "tone": "bull"})
        elif t_close < min(past_19_closes):
            signals.append({"label": "破20日低", "tone": "bear"})

    # MA5 / MA10 crossover
    if len(closes) >= 11:
        ma5_t = sum(closes[-5:]) / 5
        ma10_t = sum(closes[-10:]) / 10
        ma5_y = sum(closes[-6:-1]) / 5
        ma10_y = sum(closes[-11:-1]) / 10
        if ma5_y <= ma10_y and ma5_t > ma10_t:
            signals.append({"label": "均線金叉", "tone": "bull"})
        elif ma5_y >= ma10_y and ma5_t < ma10_t:
            signals.append({"label": "均線死叉", "tone": "bear"})

    # Gap up / down
    if float(today.low_price) > float(yest.high_price):
        signals.append({"label": "跳空漲", "tone": "bull"})
    elif float(today.high_price) < float(yest.low_price):
        signals.append({"label": "跳空跌", "tone": "bear"})

    # Volume surge
    if len(vols) >= 6:
        avg_vol_5 = sum(vols[-6:-1]) / 5
        if avg_vol_5 > 0 and vols[-1] > avg_vol_5 * 1.5:
            signals.append({"label": "量增", "tone": "bull" if t_close >= y_close else "bear"})

    return ma_trend, ma_tone, signals[:3]


@router.get("/api/twstock/rank_detail/{rank_folder}/{filename}")
async def get_twstock_rank_detail(
    rank_folder: str,
    filename: str,
    db: Session = Depends(get_db),
):
    folder = rank_folder.strip()
    if folder not in _ALLOWED_RANK_FOLDERS:
        raise HTTPException(status_code=400, detail="Invalid rank folder")

    safe_name = Path(filename).name
    rank_file = Path("static/assets/twstock/mylist") / folder / safe_name
    if not rank_file.is_file():
        return {"rank_date": "", "stocks": []}

    try:
        with open(rank_file, "r", encoding="utf-8") as f:
            stock_codes = [str(c).strip() for c in json.load(f)[:100] if str(c).strip()]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read rank file: {e}")

    if not stock_codes:
        return {"rank_date": "", "stocks": []}

    date_part = safe_name.replace(".json", "").split("_")[-1]
    rank_date_compact = date_part if len(date_part) == 8 and date_part.isdigit() else ""
    rank_date_formatted = (
        f"{rank_date_compact[:4]}-{rank_date_compact[4:6]}-{rank_date_compact[6:]}"
        if rank_date_compact
        else ""
    )

    stock_infos = await get_stock_info_batch(StockCodeList(stock_codes=stock_codes), db)
    info_map = {s.stock_code: s for s in stock_infos}

    # Fetch all 30-day transaction rows for these stocks in one query
    tx_rows = (
        db.query(StockTransactionData)
        .filter(StockTransactionData.stock_code.in_(stock_codes))
        .order_by(StockTransactionData.trade_date.asc())
        .all()
    )
    tx_by_code: dict[str, list[StockTransactionData]] = {}
    for r in tx_rows:
        tx_by_code.setdefault(r.stock_code, []).append(r)

    # Map rank_date quotes from DB, with dailydata fallback for missing stocks
    rank_quote_map: dict[str, dict] = {}
    if rank_date_compact:
        for code in stock_codes:
            for r in tx_by_code.get(code, []):
                if r.trade_date == rank_date_compact:
                    rank_quote_map[code] = {
                        "closing_price": float(r.close_price) if r.close_price is not None else "N/A",
                        "trade_volume": int(r.volume) if r.volume is not None else 0,
                    }
                    break

        missing_rank_codes = [c for c in stock_codes if c not in rank_quote_map]
        dailydata_dir = Path("static/assets/twstock/dailydata")
        if missing_rank_codes and dailydata_dir.is_dir():
            missing_set = set(missing_rank_codes)
            twse_file = dailydata_dir / f"STOCK_DAY_ALL_{rank_date_compact}.json"
            if twse_file.is_file():
                try:
                    with open(twse_file, "r", encoding="utf-8") as f:
                        for item in json.load(f):
                            c = str(item.get("Code", "")).strip()
                            if c in missing_set:
                                try:
                                    cp = float(str(item.get("ClosingPrice", "")).replace(",", "").strip())
                                except Exception:
                                    cp = "N/A"
                                try:
                                    tv = round(int(float(str(item.get("TradeVolume", "0")).replace(",", "").strip())) / 1000)
                                except Exception:
                                    tv = 0
                                rank_quote_map[c] = {"closing_price": cp, "trade_volume": tv}
                except Exception:
                    pass

            tpex_file = dailydata_dir / f"tpex_mainboard_daily_close_quotes_{rank_date_compact}.json"
            if tpex_file.is_file():
                try:
                    with open(tpex_file, "r", encoding="utf-8") as f:
                        for item in json.load(f):
                            c = str(item.get("SecuritiesCompanyCode", "")).strip()
                            if c in missing_set and c not in rank_quote_map:
                                try:
                                    cp = float(str(item.get("Close", "")).replace(",", "").strip())
                                except Exception:
                                    cp = "N/A"
                                try:
                                    tv = round(int(float(str(item.get("TradingShares", "0")).replace(",", "").strip())) / 1000)
                                except Exception:
                                    tv = 0
                                rank_quote_map[c] = {"closing_price": cp, "trade_volume": tv}
                except Exception:
                    pass

    stocks = []
    for idx, code in enumerate(stock_codes, start=1):
        info = info_map.get(code)
        recs = tx_by_code.get(code, [])
        ma_trend, ma_tone, signals = _compute_stock_status(recs)
        rq = rank_quote_map.get(code)
        stocks.append({
            "rank": idx,
            "stock_code": code,
            "stock_name": info.stock_name if info else "",
            "trade_market": info.trade_market if info else "TWSE",
            "closing_price": rq["closing_price"] if rq else "N/A",
            "trade_volume": rq["trade_volume"] if rq else 0,
            "ma_trend": ma_trend,
            "ma_tone": ma_tone,
            "signals": signals,
        })

    return {"rank_date": rank_date_formatted, "stocks": stocks}


@router.post("/api/twstock/stocks_status_batch")
async def get_twstock_stocks_status_batch(
    request: StockCodeList,
    db: Session = Depends(get_db),
):
    stock_codes = [str(c).strip() for c in request.stock_codes if str(c).strip()]
    if not stock_codes:
        return {}

    tx_rows = (
        db.query(StockTransactionData)
        .filter(StockTransactionData.stock_code.in_(stock_codes))
        .order_by(StockTransactionData.trade_date.asc())
        .all()
    )
    tx_by_code: dict[str, list[StockTransactionData]] = {}
    for r in tx_rows:
        tx_by_code.setdefault(r.stock_code, []).append(r)

    result: dict[str, dict] = {}
    for code in stock_codes:
        recs = tx_by_code.get(code, [])
        ma_trend, ma_tone, signals = _compute_stock_status(recs)
        latest = recs[-1] if recs else None
        latest_date = ""
        if latest and latest.trade_date and len(latest.trade_date) == 8:
            latest_date = f"{latest.trade_date[:4]}-{latest.trade_date[4:6]}-{latest.trade_date[6:]}"
        result[code] = {
            "latest_date": latest_date,
            "closing_price": float(latest.close_price) if latest and latest.close_price is not None else "N/A",
            "trade_volume": int(latest.volume) if latest and latest.volume is not None else 0,
            "ma_trend": ma_trend,
            "ma_tone": ma_tone,
            "signals": signals,
        }
    return result
