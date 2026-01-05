from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm
from typing import Union
from contextlib import asynccontextmanager
from .models import Token
from .dependencies import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
from .db import db
from datetime import timedelta
import logging

# Routers
from .routers import instruments, orders, trades, portfolio

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger("bajaj_broking_sim")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    db.connect()
    await db.init_db()
    yield
    # Shutdown
    db.close()

app = FastAPI(
    title="Bajaj Broking Simulation API",
    description="A simulated trading backend",
    version="1.0.0",
    lifespan=lifespan
)

# Global Exception Handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {exc}")
    # Don't expose internal errors in full detail in production, but for debug:
    return JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error"}
    )

# Include Routers
app.include_router(instruments.router)
app.include_router(orders.router)
app.include_router(trades.router)
app.include_router(portfolio.router)

# Auth Endpoint
@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    # Mock User Validation: Allow 'testuser' with 'password'
    if form_data.username != "testuser" or form_data.password != "password":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": form_data.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/")
def read_root():
    return {"message": "Welcome to Bajaj Broking Simulation API"}
