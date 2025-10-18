from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import projects, worldbuilding, drafting

app = FastAPI(
    title="Novelist's Assistant API",
    description="Gemini-powered collaborative novel writing assistant",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(projects.router)
app.include_router(worldbuilding.router)
app.include_router(drafting.router)


@app.get("/")
async def root():
    return {
        "message": "Novelist's Assistant API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
