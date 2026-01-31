from typing import Dict, Any, List
from ..core.conjugator import PulaarConjugator
from ..core.exceptions import ALKINALException
from ..models.schemas import ConjugationRequest, ConjugationResponse
from pathlib import Path


class ConjugationService:
    """Service de conjugaison"""
    
    def __init__(self, data_dir: Path = None):
        """Initialise le service"""
        self.conjugator = PulaarConjugator(data_dir)
    
    def conjugate_verb(self, request: ConjugationRequest) -> ConjugationResponse:
        """
        Conjugue un verbe selon les paramètres
        
        Args:
            request: Requête de conjugaison
            
        Returns:
            Réponse de conjugaison
        """
        try:
            # Conjuguer le verbe
            conjugated = self.conjugator.conjugate(
                verb=request.verb,
                tense=request.tense,
                person=request.person.value,
                negative=request.negative,
                relative=request.relative,
                contracted=request.contracted
            )
            
            # Récupérer les informations du verbe
            verb_info = self.conjugator.get_verb_details(request.verb)
            
            # Construire la réponse
            return ConjugationResponse(
                conjugated=conjugated,
                base=verb_info["base"],
                verb_type=verb_info["type"],
                infinitive=request.verb,
                tense=request.tense,
                person=request.person.value,
                negative=request.negative,
                relative=request.relative
            )
            
        except ALKINALException as e:
            raise e
        except Exception as e:
            # Erreur inattendue
            raise ALKINALException(f"Erreur lors de la conjugaison: {str(e)}")
    
    def get_all_conjugations(
        self,
        verb: str,
        person: str = "first_singular",
        negative: bool = False
    ) -> Dict[str, Any]:
        """
        Récupère toutes les conjugaisons d'un verbe
        
        Args:
            verb: Verbe à conjuguer
            person: Personne grammaticale
            negative: Forme négative
            
        Returns:
            Dictionnaire avec toutes les conjugaisons
        """
        try:
            conjugations = self.conjugator.conjugate_all_tenses(verb, person, negative)
            
            return {
                "verb": verb,
                "person": person,
                "negative": negative,
                "conjugations": conjugations
            }
            
        except ALKINALException as e:
            raise e
        except Exception as e:
            raise ALKINALException(f"Erreur lors de la récupération des conjugaisons: {str(e)}")
    
    def get_verb_info(self, verb: str) -> Dict[str, Any]:
        """
        Récupère les informations d'un verbe
        
        Args:
            verb: Verbe à analyser
            
        Returns:
            Informations du verbe
        """
        try:
            return self.conjugator.get_verb_details(verb)
        except ALKINALException as e:
            raise e
        except Exception as e:
            raise ALKINALException(f"Erreur lors de la récupération des informations: {str(e)}")
    
    def get_all_verbs(self) -> Dict[str, Any]:
        """Récupère tous les verbes disponibles"""
        try:
            parser = self.conjugator.parser
            return parser.get_all_verbs()
        except Exception as e:
            raise ALKINALException(f"Erreur lors de la récupération des verbes: {str(e)}")
    
    def get_available_tenses(self) -> List[str]:
        """Récupère les temps disponibles"""
        try:
            return self.conjugator.get_available_tenses()
        except Exception as e:
            raise ALKINALException(f"Erreur lors de la récupération des temps: {str(e)}")
    
    def get_available_persons(self) -> List[str]:
        """Récupère les personnes disponibles"""
        try:
            return self.conjugator.get_available_persons()
        except Exception as e:
            raise ALKINALException(f"Erreur lors de la récupération des personnes: {str(e)}")
    
    def validate_verb(self, verb: str) -> Dict[str, Any]:
        """
        Valide un verbe
        
        Args:
            verb: Verbe à valider
            
        Returns:
            Résultat de validation
        """
        try:
            is_valid = self.conjugator.parser.is_valid_verb(verb)
            verb_info = self.conjugator.get_verb_details(verb) if is_valid else None
            
            return {
                "valid": is_valid,
                "verb": verb,
                "details": verb_info
            }
        except Exception as e:
            return {
                "valid": False,
                "verb": verb,
                "error": str(e)
            }