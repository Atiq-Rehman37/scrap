from fastapi import FastAPI
from routes.search_routes import router as search_router
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()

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


@app.get("/")
def home():

    return {
        "message": "Price Comparison API is running"
    }