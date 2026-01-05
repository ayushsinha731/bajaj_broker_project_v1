import uuid
from datetime import datetime
from .models import OrderCreate, Order, OrderStatus, OrderType, OrderStyle, Trade
from .db import db

class TradeService:
    @staticmethod
    async def place_order(order_data: OrderCreate, user_id: str) -> Order:
        # Create Order object
        order = Order(
            orderId=str(uuid.uuid4()),
            symbol=order_data.symbol,
            quantity=order_data.quantity,
            price=order_data.price,
            orderType=order_data.orderType,
            orderStyle=order_data.orderStyle,
            status=OrderStatus.NEW,
            timestamp=datetime.utcnow()
        )
        
        # Add to DB
        await db.add_order(order)
        
        # Attempt Execution
        await TradeService._try_execute_order(order, user_id)
        
        # Reload order to get updated status if it changed
        updated_order = await db.get_order(order.orderId)
        return updated_order

    @staticmethod
    async def _try_execute_order(order: Order, user_id: str):
        instrument = await db.get_instrument(order.symbol)
        if not instrument:
            await db.update_order_status(order.orderId, OrderStatus.REJECTED)
            return

        executed = False
        execution_price = 0.0

        # SIMULATION LOGIC
        if order.orderStyle == OrderStyle.MARKET:
            executed = True
            execution_price = instrument.lastTradedPrice
        elif order.orderStyle == OrderStyle.LIMIT:
            if order.orderType == OrderType.BUY:
                if order.price >= instrument.lastTradedPrice:
                    executed = True
                    execution_price = order.price 
                else:
                    await db.update_order_status(order.orderId, OrderStatus.PLACED)
            elif order.orderType == OrderType.SELL:
                if order.price <= instrument.lastTradedPrice:
                    executed = True
                    execution_price = order.price
                else:
                    await db.update_order_status(order.orderId, OrderStatus.PLACED)

        if executed:
            await db.update_order_status(order.orderId, OrderStatus.EXECUTED)
            
            trade = Trade(
                tradeId=str(uuid.uuid4()),
                orderId=order.orderId,
                symbol=order.symbol,
                quantity=order.quantity,
                price=execution_price,
                timestamp=datetime.utcnow(),
                buyer=user_id if order.orderType == OrderType.BUY else "MARKET",
                seller=user_id if order.orderType == OrderType.SELL else "MARKET"
            )
            await db.add_trade(trade)
