from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from core.config import settings
from db.mongodb import connect_to_mongo, close_mongo_connection, ping_mongodb
from api.notes.router import router as notes_router
from api.calendar.router import router as calendar_router
from api.auth.router import router as auth_router
from api.stats.router import router as stats_router
from api.dependencies import get_current_username

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(notes_router, prefix="/api/v1/notes", tags=["notes"], dependencies=[Depends(get_current_username)])
app.include_router(calendar_router, prefix="/api/v1/calendar/events", tags=["calendar"], dependencies=[Depends(get_current_username)])
app.include_router(stats_router, prefix="/api/v1/stats", tags=["stats"], dependencies=[Depends(get_current_username)])
app.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])

@app.on_event("startup")
async def startup_event():
    await connect_to_mongo()

@app.on_event("shutdown")
async def shutdown_event():
    await close_mongo_connection()

@app.get("/healthz")
async def health_check():
    """
    Health check endpoint to verify database connection.
    """
    return await ping_mongodb()