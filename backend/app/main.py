from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Import routers and database manager
from api.ws import router as ws_router

from api.auth import router as auth_router

from db.mongodb import connect_to_mongo, close_mongo_connection\

# Define lifespan events (startup and shutdown)
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Connect to database on startup
    await connect_to_mongo()
    yield
    # Close database connection on shutdown
    await close_mongo_connection()

# Initialize FastAPI with the lifespan
app = FastAPI(lifespan=lifespan)

# Add CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"], 
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"], 
)

# Include Routers
app.include_router(auth_router)
app.include_router(ws_router)

@app.get("/")
def home():
    return {"message": "Backend Server is Running!"}