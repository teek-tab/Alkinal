import json
from pathlib import Path
from typing import Dict, Any, Tuple
from .exceptions import InvalidVerbError, VerbNotFoundError


class VerbParser:
    """Analyseur de verbes Pulaar"""
    
    # Types de verbes supportés
    VERB_TYPES = ["ugol", "agol", "egol", "gol"]
    
    def __init__(self, data_dir: Path = None):
        """Initialise l'analyseur avec les données"""
        if data_dir is None:
            data_dir = Path(__file__).parent.parent / "data"
        
        self.data_dir = data_dir
        self.verbs_data = self._load_json("verbs.json")
        self.pronouns = self._load_json("pronouns.json")
        self.rules = self._load_json("conjugation_rules.json")
    
    def _load_json(self, filename: str) -> Dict[str, Any]:
        """Charge un fichier JSON"""
        filepath = self.data_dir / filename
        if not filepath.exists():
            return {}
        
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def extract_base(self, verb: str) -> str:
        """
        Extrait la base d'un verbe à l'infinitif
        
        Args:
            verb: Verbe à l'infinitif (ex: "windugol")
            
        Returns:
            Base du verbe (ex: "wind")
            
        Raises:
            InvalidVerbError: Si le verbe n'a pas une terminaison valide
        """
        # Vérifier dans le dictionnaire des verbes
        if verb in self.verbs_data:
            return self.verbs_data[verb].get("base", verb)
        
        # Extraire la base depuis l'infinitif
        for verb_type in self.VERB_TYPES:
            if verb.endswith(verb_type):
                return verb[:-len(verb_type)]
        
        # Vérifier les terminaisons courtes
        if verb.endswith("ol"):
            return verb[:-2]
        
        raise InvalidVerbError(f"Verbe invalide: '{verb}'. Terminaisons supportées: {self.VERB_TYPES}")
    
    def get_verb_type(self, verb: str) -> str:
        """
        Détermine le type d'un verbe
        
        Args:
            verb: Verbe à l'infinitif
            
        Returns:
            Type du verbe (ugol, agol, egol, gol)
        """
        # Vérifier dans le dictionnaire
        if verb in self.verbs_data:
            return self.verbs_data[verb].get("type", "ugol")
        
        # Déterminer depuis la terminaison
        for verb_type in self.VERB_TYPES:
            if verb.endswith(verb_type):
                return verb_type
        
        # Par défaut ou terminaison courte
        if verb.endswith("ol"):
            return "gol"
        
        return "ugol"  # Par défaut
    
    def get_verb_info(self, verb: str) -> Dict[str, Any]:
        """
        Récupère les informations complètes sur un verbe
        
        Args:
            verb: Verbe à l'infinitif
            
        Returns:
            Dictionnaire avec les informations du verbe
        """
        base = self.extract_base(verb)
        verb_type = self.get_verb_type(verb)
        
        info = {
            "infinitive": verb,
            "base": base,
            "type": verb_type,
            "meaning": self.verbs_data.get(verb, {}).get("meaning", ""),
            "regular": self.verbs_data.get(verb, {}).get("regular", True)
        }
        
        return info
    
    def is_valid_verb(self, verb: str) -> bool:
        """Vérifie si un verbe est valide"""
        try:
            self.extract_base(verb)
            return True
        except InvalidVerbError:
            return False
    
    def get_all_verbs(self) -> Dict[str, Dict[str, Any]]:
        """Récupère tous les verbes"""
        return self.verbs_data
    
    def get_all_pronouns(self) -> Dict[str, Any]:
        """Récupère tous les pronoms"""
        return self.pronouns
    
    def get_conjugation_rules(self) -> Dict[str, Any]:
        """Récupère les règles de conjugaison"""
        return self.rules