from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum


class Person(str, Enum):
    """Enumération des personnes grammaticales"""
    FIRST_SINGULAR = "first_singular"
    SECOND_SINGULAR = "second_singular"
    THIRD_SINGULAR = "third_singular"
    FIRST_PLURAL_INCLUSIVE = "first_plural_inclusive"
    FIRST_PLURAL_EXCLUSIVE = "first_plural_exclusive"
    SECOND_PLURAL = "second_plural"
    THIRD_PLURAL = "third_plural"


class ConjugationRequest(BaseModel):
    """Requête de conjugaison"""
    
    verb: str = Field(
        ...,
        description="Verbe à l'infinitif (ex: 'windugol')",
        min_length=3,
        max_length=50,
        pattern=r'^[a-zɓɗƴŋɲ]+[a-zɓɗƴŋɲ\s\-]*[a-zɓɗƴŋɲ]+$'
    )
    
    tense: str = Field(
        ...,
        description="Temps de conjugaison (ex: 'present_habitual')",
        min_length=3,
        max_length=30
    )
    
    person: Person = Field(
        default=Person.FIRST_SINGULAR,
        description="Personne grammaticale"
    )
    
    negative: bool = Field(
        default=False,
        description="Forme négative"
    )
    
    relative: bool = Field(
        default=False,
        description="Forme relative (ko...)"
    )
    
    contracted: bool = Field(
        default=False,
        description="Utiliser la forme contractée des pronoms"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "verb": "windugol",
                "tense": "present_habitual",
                "person": "first_singular",
                "negative": False,
                "relative": False,
                "contracted": False
            }
        }


class ConjugationResponse(BaseModel):
    """Réponse de conjugaison"""
    
    conjugated: str = Field(..., description="Forme conjuguée")
    base: str = Field(..., description="Base du verbe")
    verb_type: str = Field(..., description="Type du verbe")
    infinitive: str = Field(..., description="Verbe à l'infinitif")
    tense: str = Field(..., description="Temps utilisé")
    person: str = Field(..., description="Personne utilisée")
    negative: bool = Field(..., description="Forme négative")
    relative: bool = Field(..., description="Forme relative")
    
    class Config:
        json_schema_extra = {
            "example": {
                "conjugated": "miɗo winda",
                "base": "wind",
                "verb_type": "ugol",
                "infinitive": "windugol",
                "tense": "present_habitual",
                "person": "first_singular",
                "negative": False,
                "relative": False
            }
        }


class VerbDetails(BaseModel):
    """Détails d'un verbe"""
    
    infinitive: str = Field(..., description="Verbe à l'infinitif")
    base: str = Field(..., description="Base du verbe")
    verb_type: str = Field(..., description="Type du verbe")
    meaning: Optional[str] = Field(None, description="Signification")
    regular: bool = Field(..., description="Verbe régulier")
    
    class Config:
        json_schema_extra = {
            "example": {
                "infinitive": "windugol",
                "base": "wind",
                "verb_type": "ugol",
                "meaning": "écrire",
                "regular": True
            }
        }


class AllConjugationsResponse(BaseModel):
    """Toutes les conjugaisons d'un verbe"""
    
    verb: str = Field(..., description="Verbe à l'infinitif")
    conjugations: Dict[str, str] = Field(..., description="Conjugaisons par temps")
    
    class Config:
        json_schema_extra = {
            "example": {
                "verb": "windugol",
                "conjugations": {
                    "present_habitual": "miɗo winda",
                    "present_accomplished": "miɗo windi",
                    "past_simple": "mi windi"
                }
            }
        }


class HealthResponse(BaseModel):
    """Réponse de santé de l'API"""
    
    status: str = Field(..., description="Statut de l'API")
    version: str = Field(..., description="Version de l'API")
    uptime: Optional[float] = Field(None, description="Temps de fonctionnement en secondes")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "version": "0.1.0",
                "uptime": 3600.5
            }
        }


class ErrorResponse(BaseModel):
    """Réponse d'erreur"""
    
    error: str = Field(..., description="Message d'erreur")
    detail: Optional[str] = Field(None, description="Détail de l'erreur")
    code: Optional[str] = Field(None, description="Code d'erreur")
    
    class Config:
        json_schema_extra = {
            "example": {
                "error": "Verbe non trouvé",
                "detail": "Le verbe 'xyz' n'existe pas dans la base de données",
                "code": "VERB_NOT_FOUND"
            }
        }