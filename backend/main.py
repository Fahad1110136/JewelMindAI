from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
import json
from pathlib import Path

app = FastAPI(title="JewelMind AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- SECURITY SETUP ---
SECRET_KEY = "super-secret-fyp-key" # In production, use environment variables
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/login")

# Fake Database
FAKE_USERS_DB = {
    "owner": {
        "username": "owner",
        "full_name": "Shop Owner",
        "hashed_password": pwd_context.hash("password123"),
        "role": "owner"
    },
    "staff": {
        "username": "staff",
        "full_name": "Shop Staff",
        "hashed_password": pwd_context.hash("staff123"),
        "role": "staff"
    }
}

FAKE_INVENTORY = [
    {"id": 1, "category": "Rings", "item_name": "Gold Plated Ring", "stock": 45},
    {"id": 2, "category": "Earrings & Tops", "item_name": "Kundan Jhumka", "stock": 12},
    {"id": 3, "category": "Bangles, Kangan & Karay", "item_name": "Bridal Kangan Set", "stock": 8},
]

# --- MODELS ---
class Token(BaseModel):
    access_token: str
    token_type: str

class InventoryItem(BaseModel):
    category: str
    item_name: str
    stock: int

# --- HELPERS ---
def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None or username not in FAKE_USERS_DB:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        return FAKE_USERS_DB[username]
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

# --- ROUTES ---
@app.post("/api/login", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = FAKE_USERS_DB.get(form_data.username)
    if not user or not pwd_context.verify(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    
    access_token = create_access_token(data={"sub": user["username"], "role": user["role"]})
    return {"access_token": access_token, "token_type": "bearer"}

@app.get("/api/summary")
def get_summary(current_user: dict = Depends(get_current_user)):
    with open(Path("outputs/summary.json"), "r") as f:
        return json.load(f)

@app.get("/api/forecast")
def get_forecast(current_user: dict = Depends(get_current_user)):
    with open(Path("outputs/forecast.json"), "r") as f:
        return json.load(f)

@app.get("/api/inventory")
def get_inventory(current_user: dict = Depends(get_current_user)):
    return FAKE_INVENTORY

@app.post("/api/inventory")
def add_inventory(item: InventoryItem, current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "owner":
        raise HTTPException(status_code=403, detail="Only owners can add inventory")
    new_item = {"id": len(FAKE_INVENTORY) + 1, **item.dict()}
    FAKE_INVENTORY.append(new_item)
    return new_item

class SaleRecord(BaseModel):
    item_id: int
    quantity: int

@app.post("/api/sales")
def record_sale(sale: SaleRecord, current_user: dict = Depends(get_current_user)):
    # Both owners and staff can record sales
    for item in FAKE_INVENTORY:
        if item["id"] == sale.item_id:
            if item["stock"] < sale.quantity:
                raise HTTPException(status_code=400, detail="Not enough stock available")
            
            # Deduct stock
            item["stock"] -= sale.quantity
            return {"status": "success", "new_stock": item["stock"], "item": item}
            
    raise HTTPException(status_code=404, detail="Item not found")