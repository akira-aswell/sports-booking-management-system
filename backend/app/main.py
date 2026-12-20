from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, courts, sports, bookings, notifications, tournaments, admin
from app.core.config import settings

app = FastAPI(
    title="DatSan API — Complete Demo",
    version="1.0.0",
    description="Quản lý đặt sân, thanh toán mô phỏng và tổ chức giải đấu. Development/demo, chưa sẵn sàng production.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[x.strip() for x in settings.cors_origins.split(",") if x.strip()],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(sports.router, prefix="/api")
app.include_router(courts.router, prefix="/api")
app.include_router(bookings.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")
app.include_router(tournaments.router, prefix="/api")
app.include_router(admin.router, prefix="/api")


@app.get("/api/health", tags=["System"])
def health():
    return {"status": "ok", "version": "1.0.0", "booking_engine": "enabled", "payments": "DEMO_ONLY"}
