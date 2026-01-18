from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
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
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routes
from app.routes import health, plex, collections, templates, yaml_routes, config

# Include routers
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(config.router, prefix="/api", tags=["Configuration"])
app.include_router(plex.router, prefix="/api/plex", tags=["Plex"])
app.include_router(collections.router, prefix="/api/collections", tags=["Collections"])
app.include_router(templates.router, prefix="/api/templates", tags=["Templates"])
app.include_router(yaml_routes.router, prefix="/api/yaml", tags=["YAML Configuration"])

# Mount static files
app.mount("/assets", StaticFiles(directory="assets"), name="assets")

# Root redirect to setup or main app
@app.get("/", response_class=HTMLResponse)
async def root():
    """Redirect to setup if not configured, otherwise show main app"""
    config_file = Path("config/app_config.json")
    
    if not config_file.exists():
        setup_path = Path("templates/setup.html")
        if setup_path.exists():
            return setup_path.read_text()
        return RedirectResponse(url="/setup")
    
    return """
    <html>
        <head>
            <title>Constella</title>
            <style>
                body {
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                    background: #0f172a;
                    color: #e2e8f0;
                    margin: 0;
                    padding: 40px 20px;
                    text-align: center;
                }
                h1 {
                    font-size: 3rem;
                    background: linear-gradient(135deg, #3B82F6 0%, #8B5CF6 100%);
                    -webkit-background-clip: text;
                    -webkit-text-fill-color: transparent;
                    margin-bottom: 20px;
                }
                .subtitle {
                    color: #94A3B8;
                    font-size: 1.2rem;
                    margin-bottom: 40px;
                }
                .links {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                    gap: 20px;
                    max-width: 800px;
                    margin: 0 auto;
                }
                .links a {
                    padding: 20px;
                    background: #1e293b;
                    color: #e2e8f0;
                    text-decoration: none;
                    border-radius: 8px;
                    border: 1px solid #334155;
                    transition: all 0.3s;
                }
                .links a:hover {
                    border-color: #3B82F6;
                    transform: translateY(-2px);
                    box-shadow: 0 10px 30px rgba(59, 130, 246, 0.2);
                }
                .icon {
                    font-size: 2rem;
                    display: block;
                    margin-bottom: 10px;
                }
            </style>
        </head>
        <body>
            <h1>🌟 Constella</h1>
            <p class="subtitle">Your media universe, organized</p>
            <div class="links">
                <a href="/api/docs">
                    <span class="icon">📚</span>
                    API Documentation
                </a>
                <a href="/api/plex/libraries">
                    <span class="icon">📺</span>
                    View Libraries
                </a>
                <a href="/api/templates/list">
                    <span class="icon">🎬</span>
                    Browse Templates
                </a>
                <a href="/setup">
                    <span class="icon">⚙️</span>
                    Settings
                </a>
            </div>
        </body>
    </html>
    """

@app.get("/setup", response_class=HTMLResponse)
async def setup():
    """Show setup page"""
    setup_path = Path("templates/setup.html")
    if setup_path.exists():
        return setup_path.read_text()
    raise HTTPException(status_code=404, detail="Setup page not found")

@app.on_event("startup")
async def startup_event():
    """Initialize app on startup"""
    logger.info("🌟 Constella starting up...")
    
    Path("logs").mkdir(exist_ok=True)
    Path("assets").mkdir(exist_ok=True)
    Path("config").mkdir(exist_ok=True)
    Path("templates").mkdir(exist_ok=True)
    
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
