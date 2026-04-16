from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.database import get_database
from app.auth.service import verify_password, create_access_token, hash_password
from app.config import settings

router = APIRouter()


class LoginRequest(BaseModel):
    email: str
    password: str
    client_id: str

class SignupRequest(BaseModel):
    email: str
    password: str
    name: str
    client_id: str

def get_user_collection_name(client_id: str) -> str:
    """Returns the MongoDB collection name for a given client."""
    if client_id.lower() == "fedfina":
        return "fedfina_users"
    return "users"


@router.post("/login")
async def login(body: LoginRequest):
    if settings.client_id and body.client_id.lower() != settings.client_id.lower():
        raise HTTPException(status_code=403, detail=f"Server is configured exclusively for {settings.client_id}")

    db   = get_database()
    col_name = get_user_collection_name(body.client_id)
    user = await db[col_name].find_one({"email": body.email})
    if not user or not verify_password(body.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    user_client_id = user.get("client_id", "fedfina")
    if user_client_id != body.client_id:
        raise HTTPException(status_code=403, detail=f"User is not registered for {body.client_id} platform")

    return {
        "access_token": create_access_token({"sub": user["email"]}),
        "token_type": "bearer",
        "name": user.get("name", "User"),
        "client_id": user_client_id,
    }


@router.post("/signup")
async def signup(body: SignupRequest):
    print(f"[AUTH] Signup attempt for: {body.email} (Client: {body.client_id})")
    if settings.client_id and body.client_id.lower() != settings.client_id.lower():
        print(f"[AUTH] Signup rejected: Server locked to {settings.client_id}")
        raise HTTPException(status_code=403, detail=f"Server is configured exclusively for {settings.client_id}")

    try:
        db = get_database()
        col_name = get_user_collection_name(body.client_id)

        if await db[col_name].find_one({"email": body.email}):
            print(f"[AUTH] Signup failed: {body.email} already exists in {col_name}")
            raise HTTPException(status_code=400, detail="User already exists")

        new_user = {
            "email": body.email,
            "hashed_password": hash_password(body.password),
            "name": body.name,
            "role": "user",
            "client_id": body.client_id,
        }
        await db[col_name].insert_one(new_user)
        print(f"[AUTH] Signup successful for: {body.email}")

        return {
            "access_token": create_access_token({"sub": body.email}),
            "token_type": "bearer",
            "name": body.name,
            "client_id": body.client_id,
        }
    except HTTPException:
        raise
    except Exception as e:
        print(f"[AUTH] Signup error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Database error during signup: {str(e)}")




@router.post("/seed-fedfina-admin")
async def seed_fedfina_admin():
    """Create Fedfina admin user. Run once then disable."""
    db    = get_database()
    email = "admin@fedfina.com"
    col_name = "fedfina_users"
    if await db[col_name].find_one({"email": email}):
        return {"message": "Fedfina admin already exists"}
    await db[col_name].insert_one({
        "email":           email,
        "hashed_password": hash_password("FedfinaAdmin@1234"),
        "name":            "Fedfina Admin",
        "role":            "admin",
        "client_id":       "fedfina",
    })
    return {"message": "Fedfina admin created"}
