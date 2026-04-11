from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse

from config import settings
from database import engine, Base, check_db_connection
from routers import auth, comments, projects

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    print("Database tables created.")
    yield
    print("Shutting down application.")

def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        descdription=("Portfolio API — exposes projects, comments and authentication. "
            "All project endpoints are public. Comments require a valid JWT."
            ),
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan
    )

    _register_middleware(app)
    _register_routers(app)
    _register_exception_handlers(app)

    return app

# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------
 
def _register_middleware(app: FastAPI) -> None:
    # CORS — allow the frontend origin(s) defined in .env
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,   # e.g. ["http://localhost:3000"]
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
 
    # Reject requests with unexpected Host headers (basic security hardening)
    if settings.ENVIRONMENT == "production":
        app.add_middleware(
            TrustedHostMiddleware,
            allowed_hosts=settings.ALLOWED_HOSTS,
        )
 
 
# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
 
def _register_routers(app: FastAPI) -> None:
    API_PREFIX = "/api/v1"
 
    app.include_router(
        auth.router,
        prefix=f"{API_PREFIX}/auth",
        tags=["auth"],
    )
    app.include_router(
        projects.router,
        prefix=f"{API_PREFIX}/projects",
        tags=["projects"],
    )
    app.include_router(
        comments.router,
        prefix=f"{API_PREFIX}/projects",   # /projects/{slug}/comments
        tags=["comments"],
    )

def _register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(404)
    async def not_found_handler(request, exc):
        return JSONResponse(
            status_code=404,
            content={"detail": "Resource not found"},
        )
 
    @app.exception_handler(500)
    async def internal_error_handler(request, exc):
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error"},
        )


app = create_app()

@app.get("/health", tags=["infra"], include_in_schema=False)
async def health_check():
    db_ok = check_db_connection()
    payload = {
        "status": "ok" if db_ok else "degraded",
        "version": settings.APP_VERSION,
        "database": "ok" if db_ok else "unavailable",
    }
    status_code = 200 if db_ok else 503
    return JSONResponse(content=payload, status_code=status_code)