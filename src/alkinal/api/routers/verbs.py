from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Dict, Any
from ...services.conjugation_service import ConjugationService
from ...api.dependencies import get_conjugation_service
from ...models.schemas import ErrorResponse

router = APIRouter(prefix="/verbs", tags=["verbs"])


@router.get("")
async def list_verbs(
    limit: int = Query(100, ge=1, le=1000, description="Nombre maximum de verbes à retourner"),
    offset: int = Query(0, ge=0, description="Décalage pour la pagination"),
    search: str = Query(None, description="Terme de recherche"),
    verb_type: str = Query(None, description="Filtrer par type de verbe"),
    service: ConjugationService = Depends(get_conjugation_service)
):
    """
    Liste tous les verbes disponibles avec pagination et filtres
    
    - **limit**: Nombre maximum de verbes (1-1000)
    - **offset**: Décalage pour la pagination
    - **search**: Recherche dans les verbes
    - **verb_type**: Filtrer par type (ugol, agol, egol, gol)
    """
    try:
        all_verbs = service.get_all_verbs()
        
        # Appliquer les filtres
        filtered_verbs = {}
        for verb, info in all_verbs.items():
            # Filtre de type
            if verb_type and info.get("type") != verb_type:
                continue
            
            # Filtre de recherche
            if search and search.lower() not in verb.lower():
                continue
            
            filtered_verbs[verb] = info
        
        # Pagination
        verbs_list = list(filtered_verbs.items())
        paginated_verbs = verbs_list[offset:offset + limit]
        
        return {
            "verbs": dict(paginated_verbs),
            "total": len(filtered_verbs),
            "limit": limit,
            "offset": offset,
            "has_more": (offset + limit) < len(filtered_verbs)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Erreur interne du serveur", "detail": str(e)}
        )


@router.get("/types")
async def get_verb_types(
    service: ConjugationService = Depends(get_conjugation_service)
):
    """
    Récupère les statistiques par type de verbe
    """
    try:
        all_verbs = service.get_all_verbs()
        
        # Compter par type
        type_counts = {"ugol": 0, "agol": 0, "egol": 0, "gol": 0, "other": 0}
        
        for verb, info in all_verbs.items():
            verb_type = info.get("type", "other")
            if verb_type in type_counts:
                type_counts[verb_type] += 1
            else:
                type_counts["other"] += 1
        
        return {
            "types": type_counts,
            "total": sum(type_counts.values())
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Erreur interne du serveur", "detail": str(e)}
        )


@router.get("/random")
async def get_random_verb(
    count: int = Query(1, ge=1, le=10, description="Nombre de verbes aléatoires"),
    service: ConjugationService = Depends(get_conjugation_service)
):
    """
    Récupère des verbes aléatoires
    
    - **count**: Nombre de verbes aléatoires (1-10)
    """
    try:
        import random
        all_verbs = service.get_all_verbs()
        
        if not all_verbs:
            return {"verbs": [], "count": 0}
        
        # Sélectionner aléatoirement
        verbs_list = list(all_verbs.keys())
        selected_verbs = random.sample(verbs_list, min(count, len(verbs_list)))
        
        # Récupérer les informations
        result = {}
        for verb in selected_verbs:
            result[verb] = all_verbs[verb]
        
        return {
            "verbs": result,
            "count": len(result)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Erreur interne du serveur", "detail": str(e)}
        )


@router.get("/count")
async def count_verbs(
    service: ConjugationService = Depends(get_conjugation_service)
):
    """
    Récupère le nombre total de verbes
    """
    try:
        all_verbs = service.get_all_verbs()
        return {
            "total_verbs": len(all_verbs),
            "regular_verbs": sum(1 for v in all_verbs.values() if v.get("regular", True)),
            "irregular_verbs": sum(1 for v in all_verbs.values() if not v.get("regular", True))
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Erreur interne du serveur", "detail": str(e)}
        )