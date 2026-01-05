import os
import motor.motor_asyncio
from typing import List, Optional
from .models import Instrument, InstrumentType, Order, Trade, PortfolioItem
import logging

logger = logging.getLogger("bajaj_broking_sim")

class MongoDB:
    def __init__(self):
        self.client: motor.motor_asyncio.AsyncIOMotorClient = None
        self.db = None
    
    def connect(self):
        mongo_url = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
        self.client = motor.motor_asyncio.AsyncIOMotorClient(mongo_url)
        self.db = self.client.bajaj_broking
        logger.info(f"Connected to MongoDB at {mongo_url}")

    def close(self):
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")

    async def init_db(self):
        # Seed Instruments if empty
        if await self.db.instruments.count_documents({}) == 0:
            instruments = [
                {"symbol": "RELIANCE", "exchange": "NSE", "instrumentType": "EQUITY", "lastTradedPrice": 2500.0},
                {"symbol": "TCS", "exchange": "NSE", "instrumentType": "EQUITY", "lastTradedPrice": 3200.0},
                {"symbol": "INFY", "exchange": "NSE", "instrumentType": "EQUITY", "lastTradedPrice": 1600.0},
                {"symbol": "NIFTY23OCTFUT", "exchange": "NFO", "instrumentType": "FUTURE", "lastTradedPrice": 19500.0},
            ]
            await self.db.instruments.insert_many(instruments)
            logger.info("Seeded initial instruments")

    # --- Instruments ---
    async def get_instruments(self) -> List[Instrument]:
        cursor = self.db.instruments.find({})
        items = await cursor.to_list(length=100)
        return [Instrument(**i) for i in items]

    async def get_instrument(self, symbol: str) -> Optional[Instrument]:
        doc = await self.db.instruments.find_one({"symbol": symbol})
        if doc:
            return Instrument(**doc)
        return None

    # --- Orders ---
    async def add_order(self, order: Order):
        await self.db.orders.insert_one(order.model_dump())

    async def get_order(self, order_id: str) -> Optional[Order]:
        doc = await self.db.orders.find_one({"orderId": order_id})
        if doc:
            return Order(**doc)
        return None
    
    async def update_order_status(self, order_id: str, status: str):
         await self.db.orders.update_one(
             {"orderId": order_id},
             {"$set": {"status": status}}
         )

    # --- Trades ---
    async def add_trade(self, trade: Trade):
        await self.db.trades.insert_one(trade.model_dump())
        await self._update_portfolio(trade)

    async def get_trades(self, user_id: str) -> List[Trade]:
        # Filter where user is buyer or seller
        cursor = self.db.trades.find({
            "$or": [{"buyer": user_id}, {"seller": user_id}]
        })
        items = await cursor.to_list(length=1000)
        return [Trade(**i) for i in items]

    # --- Portfolio ---
    async def _update_portfolio(self, trade: Trade):
        # We process portfolio per user.
        # Logic: Find existing item for symbol AND user_id?
        # IMPORTANT: Design decision - The initial model didn't have user_id in PortfolioItem.
        # But `db.portfolio` was per user in memory. Now it's global DB.
        # We need to distinguish users. For simplicity of migration and keeping model constant, 
        # I will assume "PortfolioItem" is fetched dynamically or stored with a user_id key even if not exposed in model.
        # Actually, let's just query/upsert based on symbol + simulated single user context for now, 
        # OR better: Add user_id to query.
        
        target_user = trade.buyer if trade.buyer != "MARKET" else trade.seller
        if target_user == "MARKET": return # Should not happen defined logic

        # Simplification: We store portfolio items in a 'portfolios' collection: { "userId": ..., "symbol": ..., ... }
        
        item_doc = await self.db.portfolios.find_one({"userId": target_user, "symbol": trade.symbol})
        
        if trade.buyer == target_user: # BUY
            if item_doc:
                current_qty = item_doc['quantity']
                current_avg = item_doc['averagePrice']
                
                total_value = (current_qty * current_avg) + (trade.quantity * trade.price)
                new_qty = current_qty + trade.quantity
                new_avg = total_value / new_qty
                
                await self.db.portfolios.update_one(
                    {"_id": item_doc["_id"]},
                    {"$set": {"quantity": new_qty, "averagePrice": new_avg}}
                )
            else:
                await self.db.portfolios.insert_one({
                    "userId": target_user,
                    "symbol": trade.symbol,
                    "quantity": trade.quantity,
                    "averagePrice": trade.price,
                    "currentValue": 0.0 # Calc on read
                })
                
        elif trade.seller == target_user: # SELL
            if item_doc:
                new_qty = item_doc['quantity'] - trade.quantity
                if new_qty <= 0:
                    await self.db.portfolios.delete_one({"_id": item_doc["_id"]})
                else:
                    await self.db.portfolios.update_one(
                        {"_id": item_doc["_id"]},
                        {"$set": {"quantity": new_qty}}
                    )

    async def get_portfolio(self, user_id: str) -> List[PortfolioItem]:
        cursor = self.db.portfolios.find({"userId": user_id})
        docs = await cursor.to_list(length=100)
        
        items = []
        for doc in docs:
            # Calc current value
            inst = await self.get_instrument(doc['symbol'])
            ltp = inst.lastTradedPrice if inst else 0.0
            
            p_item = PortfolioItem(
                symbol=doc['symbol'],
                quantity=doc['quantity'],
                averagePrice=doc['averagePrice'],
                currentValue=doc['quantity'] * ltp
            )
            items.append(p_item)
        return items

db = MongoDB()
