import time
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from .core.config import settings
from .core.exceptions import ALKINALException
from .models.schemas import HealthResponse, ErrorResponse
from .api.routers import conjugation, verbs

# Variables globales
app_start_time = time.time()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gestion du cycle de vie de l'application
    
    - Initialisation au démarrage
    - Nettoyage à l'arrêt
    """
    # Startup
    print(f"🚀 Démarrage de {settings.app_name} v{settings.app_version}")
    yield
    # Shutdown
    print(f"👋 Arrêt de {settings.app_name}")


# Création de l'application FastAPI
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="API de conjugaison intelligente pour la langue Pulaar",
    lifespan=lifespan,
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    openapi_url="/openapi.json" if settings.debug else None
)


# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Gestionnaire d'exceptions personnalisé
@app.exception_handler(ALKINALException)
async def alkinal_exception_handler(request, exc):
    """Gère les exceptions ALKINAL personnalisées"""
    return JSONResponse(
        status_code=400,
        content={
            "error": str(exc),
            "code": exc.__class__.__name__.upper()
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    """Gère les erreurs de validation Pydantic"""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " -> ".join([str(loc) for loc in error["loc"]]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=422,
        content={
            "error": "Erreur de validation",
            "detail": errors
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Gère toutes les autres exceptions"""
    import traceback
    error_detail = str(exc) if settings.debug else "Internal server error"
    
    # Log l'erreur complète
    if settings.debug:
        print(f"⚠️ Exception non gérée: {exc}")
        traceback.print_exc()
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Erreur interne du serveur",
            "detail": error_detail
        }
    )


# Routes de santé
@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["health"],
    summary="Vérifie la santé de l'API",
    response_description="Statut de santé de l'API"
)
async def health_check():
    """
    Vérifie la santé de l'API
    
    Retourne:
    - **status**: Statut de l'API (healthy/unhealthy)
    - **version**: Version de l'API
    - **uptime**: Temps de fonctionnement en secondes
    """
    uptime = time.time() - app_start_time
    return HealthResponse(
        status="healthy",
        version=settings.app_version,
        uptime=round(uptime, 2)
    )


@app.get("/", tags=["root"], include_in_schema=False)
async def root():
    """Route racine avec redirection vers la documentation"""
    return {
        "message": f"Bienvenue sur {settings.app_name} API",
        "version": settings.app_version,
        "docs_url": "/docs",
        "health_check": "/health"
    }


# Inclusion des routeurs
app.include_router(
    conjugation.router,
    prefix=settings.api_v1_prefix
)

app.include_router(
    verbs.router,
    prefix=settings.api_v1_prefix
)


# Personnalisation de la documentation OpenAPI
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    
    # Personnalisation de la documentation
    openapi_schema["info"]["contact"] = {
        "name": "ALKINAL Team",
        "email": "contact@alkinal.org"
    }
    
    openapi_schema["info"]["license"] = {
        "name": "MIT License",
        "url": "https://opensource.org/licenses/MIT"
    }
    
    # Ajout de tags dans un ordre spécifique
    openapi_schema["tags"] = [
        {
            "name": "health",
            "description": "Endpoints de santé et d'information"
        },
        {
            "name": "conjugation",
            "description": "Conjugaison des verbes Pulaar"
        },
        {
            "name": "verbs",
            "description": "Gestion et recherche des verbes"
        }
    ]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# Point d'entrée pour l'exécution directe
if __name__ == "__main__":
    import uvicorn
    
    print(f"🌍 Serveur démarré sur http://{settings.host}:{settings.port}")
    print(f"📚 Documentation: http://{settings.host}:{settings.port}/docs")
    print(f"❤️  Health check: http://{settings.host}:{settings.port}/health")
    
    uvicorn.run(
        "src.alkinal.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )