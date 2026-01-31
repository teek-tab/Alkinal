from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any
from ...services.conjugation_service import ConjugationService
from ...models.schemas import (
    ConjugationRequest,
    ConjugationResponse,
    AllConjugationsResponse,
    VerbDetails,
    ErrorResponse
)
from ...api.dependencies import get_conjugation_service
from ...core.exceptions import (
    ALKINALException,
    VerbNotFoundError,
    InvalidVerbError,
    InvalidTenseError,
    InvalidPersonError
)

router = APIRouter(prefix="/conjugate", tags=["conjugation"])


@router.post(
    "",
    response_model=ConjugationResponse,
    status_code=status.HTTP_200_OK,
    responses={
        400: {"model": ErrorResponse, "description": "Requête invalide"},
        404: {"model": ErrorResponse, "description": "Verbe non trouvé"},
        422: {"model": ErrorResponse, "description": "Erreur de validation"},
        500: {"model": ErrorResponse, "description": "Erreur interne"}
    }
)
async def conjugate_verb(
    request: ConjugationRequest,
    service: ConjugationService = Depends(get_conjugation_service)
):
    """
    Conjugue un verbe Pulaar
    
    - **verb**: Verbe à l'infinitif (ex: "windugol")
    - **tense**: Temps de conjugaison (ex: "present_habitual")
    - **person**: Personne grammaticale
    - **negative**: Forme négative (optionnel, défaut: False)
    - **relative**: Forme relative (optionnel, défaut: False)
    - **contracted**: Forme contractée (optionnel, défaut: False)
    """
    try:
        return service.conjugate_verb(request)
        
    except VerbNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": str(e), "code": "VERB_NOT_FOUND"}
        )
    except InvalidVerbError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": str(e), "code": "INVALID_VERB"}
        )
    except InvalidTenseError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": str(e), "code": "INVALID_TENSE"}
        )
    except InvalidPersonError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": str(e), "code": "INVALID_PERSON"}
        )
    except ALKINALException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": str(e), "code": "CONJUGATION_ERROR"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Erreur interne du serveur", "detail": str(e)}
        )


@router.get(
    "/{verb}/all",
    response_model=AllConjugationsResponse,
    responses={
        404: {"model": ErrorResponse, "description": "Verbe non trouvé"}
    }
)
async def get_all_conjugations(
    verb: str,
    person: str = "first_singular",
    negative: bool = False,
    service: ConjugationService = Depends(get_conjugation_service)
):
    """
    Récupère toutes les conjugaisons d'un verbe
    
    - **verb**: Verbe à l'infinitif
    - **person**: Personne grammaticale (optionnel, défaut: first_singular)
    - **negative**: Forme négative (optionnel, défaut: False)
    """
    try:
        result = service.get_all_conjugations(verb, person, negative)
        return AllConjugationsResponse(
            verb=result["verb"],
            conjugations=result["conjugations"]
        )
        
    except VerbNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": str(e), "code": "VERB_NOT_FOUND"}
        )
    except InvalidVerbError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": str(e), "code": "INVALID_VERB"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Erreur interne du serveur", "detail": str(e)}
        )


@router.get(
    "/{verb}/info",
    response_model=VerbDetails,
    responses={
        404: {"model": ErrorResponse, "description": "Verbe non trouvé"}
    }
)
async def get_verb_info(
    verb: str,
    service: ConjugationService = Depends(get_conjugation_service)
):
    """
    Récupère les informations détaillées d'un verbe
    
    - **verb**: Verbe à l'infinitif
    """
    try:
        info = service.get_verb_info(verb)
        return VerbDetails(**info)
        
    except VerbNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": str(e), "code": "VERB_NOT_FOUND"}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Erreur interne du serveur", "detail": str(e)}
        )


@router.post(
    "/validate",
    responses={
        200: {
            "description": "Résultat de validation",
            "content": {
                "application/json": {
                    "example": {
                        "valid": True,
                        "verb": "windugol",
                        "details": {
                            "infinitive": "windugol",
                            "base": "wind",
                            "type": "ugol",
                            "meaning": "écrire",
                            "regular": True
                        }
                    }
                }
            }
        }
    }
)
async def validate_verb(
    verb: str,
    service: ConjugationService = Depends(get_conjugation_service)
):
    """
    Valide un verbe Pulaar
    
    - **verb**: Verbe à valider
    """
    return service.validate_verb(verb)


@router.get("/tenses")
async def get_available_tenses(
    service: ConjugationService = Depends(get_conjugation_service)
):
    """
    Récupère la liste des temps disponibles
    """
    try:
        tenses = service.get_available_tenses()
        return {
            "tenses": tenses,
            "count": len(tenses)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Erreur interne du serveur", "detail": str(e)}
        )


@router.get("/persons")
async def get_available_persons(
    service: ConjugationService = Depends(get_conjugation_service)
):
    """
    Récupère la liste des personnes disponibles
    """
    try:
        persons = service.get_available_persons()
        return {
            "persons": persons,
            "count": len(persons)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "Erreur interne du serveur", "detail": str(e)}
        )