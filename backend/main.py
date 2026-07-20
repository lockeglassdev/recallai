from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from rag import routes

# ========== App ==========

app = FastAPI()

allowed_origins = [
    "http://localhost:57000",
    "http://127.0.0.1:57000"
]

# ========== Routers ==========

app.include_router(routes.router)

# ========== Middleware ==========

app.add_middleware(CORSMiddleware,
                   allow_origins=allowed_origins,
                   allow_methods=["*"],
                   allow_headers=["*"],
                   allow_credentials=True)