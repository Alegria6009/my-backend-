import os
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

# --- .env ---
load_dotenv()                              # só funciona local; na Vercel use Environment Variables

# --- DB ---
MONGO = os.getenv("MONGODB_URI")
if not MONGO:
    raise RuntimeError("MONGODB_URI não definido")

client = AsyncIOMotorClient(MONGO)
db = client["market"]                      # banco 'market'
users_col = db["users"]

# --- App ---
app = FastAPI(title="Py Backend Vercel")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_methods=["*"], allow_headers=["*"]
)

# --- Schemas rápidos ---
def serialize_user(u):
    u["_id"] = str(u["_id"])
    return u

# --- Rotas -------------------------------
@app.get("/")
async def root():
    return {"ok": True}

# CRUD Usuários simplificado
@app.post("/users")
async def create_user(payload: dict):
    if await users_col.find_one({"email": payload.get("email")}):
        raise HTTPException(422, "Email já cadastrado")
    await users_col.insert_one(payload)
    return serialize_user(payload)

@app.get("/users")
async def list_users():
    res = [serialize_user(u) async for u in users_col.find()]
    return res

# Login protótipo
@app.post("/auth/login")
async def login(data: dict):
    u = await users_col.find_one({"email": data.get("email"), "password": data.get("password")})
    if not u:
        raise HTTPException(401, "Credenciais inválidas")
    return {"user": serialize_user(u)}