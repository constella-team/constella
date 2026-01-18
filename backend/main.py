from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pathlib import Path
import logging
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/constella.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Constella API",
    description="Modern Plex collection manager with intelligent automation",
    version="0.1.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routes (we'll create these next)
from app.routes import health, plex, collections, templates, kometa

# Include routers
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(plex.router, prefix="/api/plex", tags=["Plex"])
app.include_router(collections.router, prefix="/api/collections", tags=["Collections"])
app.include_router(templates.router, prefix="/api/templates", tags=["Templates"])
app.include_router(kometa.router, prefix="/api/kometa", tags=["Kometa"])

# Mount static files for frontend
app.mount("/assets", StaticFiles(directory="assets"), name="assets")

# Serve frontend
@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve frontend HTML"""
    html_path = Path("templates/index.html")
    if html_path.exists():
        return html_path.read_text()
    return """
    <html>
        <head><title>Constella</title></head>
        <body>
            <h1>🌟 Constella API</h1>
            <p>Visit <a href="/api/docs">/api/docs</a> for API documentation</p>
        </body>
    </html>
    """

@app.on_event("startup")
async def startup_event():
    """Initialize app on startup"""
    logger.info("🌟 Constella starting up...")
    
    # Create necessary directories
    Path("logs").mkdir(exist_ok=True)
    Path("assets").mkdir(exist_ok=True)
    Path("config").mkdir(exist_ok=True)
    
    logger.info("✅ Constella ready!")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("👋 Constella shutting down...")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8100,
        reload=True,
        log_level="info"
    )
