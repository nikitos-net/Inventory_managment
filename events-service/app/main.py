from fastapi import FastAPI
from app.api import events, deliveries, auth, health, websocket
from fastapi.middleware.cors import CORSMiddleware
from app.settings import settings

app = FastAPI(
    title="Events Service",
    description="Сервис для управления событиями и доставками",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роутеры
app.include_router(events.router, prefix="/events", tags=["events"])
app.include_router(deliveries.router, prefix="/deliveries", tags=["deliveries"])
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(websocket.router, tags=["websocket"])

@app.get("/")
def root():
    return {"message": "Events Service API"}