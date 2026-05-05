from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import database

app = FastAPI(title="Stock Monitor Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    database.init_db()
    # Initialize default watchlist if empty
    wl = database.get_watchlist()
    if not wl:
        for s in ['AAPL', 'MSFT', 'GOOGL', 'NVDA']:
            database.add_watchlist(s)

# Models
class WatchlistSymbol(BaseModel):
    symbol: str

class AlertModel(BaseModel):
    id: str
    symbol: str
    type: str
    value: str
    active: bool = True

class AlertToggle(BaseModel):
    active: bool

class AlertHistoryModel(BaseModel):
    id: str
    symbol: str
    message: str
    timestamp: str

# API Routes
@app.get("/watchlist")
def get_watchlist():
    return database.get_watchlist()

@app.post("/watchlist")
def add_to_watchlist(data: WatchlistSymbol):
    database.add_watchlist(data.symbol)
    return {"status": "success"}

@app.delete("/watchlist/{symbol}")
def remove_from_watchlist(symbol: str):
    database.remove_watchlist(symbol)
    return {"status": "success"}

@app.get("/alerts")
def get_alerts():
    return database.get_alerts()

@app.post("/alerts")
def add_alert(data: AlertModel):
    database.add_alert(data.id, data.symbol, data.type, float(data.value), data.active)
    return {"status": "success"}

@app.delete("/alerts/{alert_id}")
def delete_alert(alert_id: str):
    database.remove_alert(alert_id)
    return {"status": "success"}

@app.put("/alerts/{alert_id}")
def toggle_alert(alert_id: str, data: AlertToggle):
    database.toggle_alert(alert_id, data.active)
    return {"status": "success"}

@app.get("/alert_history")
def get_alert_history():
    return database.get_history()

@app.post("/alert_history")
def log_alert_trigger(data: AlertHistoryModel):
    database.add_history(data.id, data.symbol, data.message, data.timestamp)
    # Automatically deactivate the alert so it doesn't keep firing constantly
    # But wait, we don't know which alert caused it exactly unless we pass the source alert ID
    return {"status": "success"}

@app.delete("/alert_history")
def clear_alert_history():
    database.clear_history()
    return {"status": "success"}
