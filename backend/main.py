
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.search_routes import router as search_router
from routes.auth_routes import router as auth_router
from routes.favorites_routes import router as favorites_router


app = FastAPI(
    title="PriceWise API",
    description="AI-Based Price Comparison and Smart Seller Recommendation API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    search_router,
    prefix="/api"
)

app.include_router(
    auth_router,
    prefix="/api"
)

app.include_router(favorites_router, prefix="/api")

@app.get("/")
def home():
    return {
        "message": "PriceWise API is running",
        "status": "success"
    }
