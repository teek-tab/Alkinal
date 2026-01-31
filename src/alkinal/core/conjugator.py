import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from .parser import VerbParser
from .exceptions import (
    ALKINALException, VerbNotFoundError, InvalidVerbError,
    InvalidTenseError, InvalidPersonError
)


class PulaarConjugator:
    """Moteur de conjugaison Pulaar"""
    
    # Définition des personnes
    PERSONS = [
        "first_singular",
        "second_singular", 
        "third_singular",
        "first_plural_inclusive",
        "first_plural_exclusive",
        "second_plural",
        "third_plural"
    ]
    
    # Définition des temps principaux
    TENSES = [
        "present_habitual",
        "present_accomplished",
        "present_progressive",
        "past_simple",
        "past_continuous",
        "past_perfect",
        "future_near",
        "future_simple",
        "future_continuous",
        "future_perfect",
        "conditional_present",
        "conditional_past",
        "subjunctive",
        "imperative"
    ]
    
    def __init__(self, data_dir: Path = None):
        """Initialise le conjugueur"""
        self.parser = VerbParser(data_dir)
        self._load_conjugation_data()
    
    def _load_conjugation_data(self):
        """Charge les données de conjugaison"""
        self.pronouns = self.parser.get_all_pronouns()
        self.rules = self.parser.get_conjugation_rules()
        
        # Initialiser les temps disponibles
        self.available_tenses = list(self.rules.get("ugol", {}).keys())
    
    def conjugate(
        self,
        verb: str,
        tense: str,
        person: str,
        negative: bool = False,
        relative: bool = False,
        contracted: bool = False
    ) -> str:
        """
        Conjugue un verbe
        
        Args:
            verb: Verbe à l'infinitif
            tense: Temps de conjugaison
            person: Personne grammaticale
            negative: Forme négative
            relative: Forme relative (ko...)
            contracted: Utiliser la forme contractée des pronoms
            
        Returns:
            Verbe conjugué
        """
        # Validation des entrées
        self._validate_inputs(verb, tense, person)
        
        # Informations sur le verbe
        verb_info = self.parser.get_verb_info(verb)
        base = verb_info["base"]
        verb_type = verb_info["type"]
        
        # Obtenir la terminaison
        ending = self._get_ending(verb_type, tense, negative, relative)
        
        # Obtenir le pronom
        pronoun = self._get_pronoun(person, tense, negative, relative, contracted)
        
        # Construction de la forme conjuguée
        if relative:
            return self._build_relative_form(pronoun, base, ending, tense, negative)
        else:
            return f"{pronoun} {base}{ending}"
    
    def _validate_inputs(self, verb: str, tense: str, person: str):
        """Valide les entrées"""
        if not self.parser.is_valid_verb(verb):
            raise InvalidVerbError(f"Verbe invalide: '{verb}'")
        
        if tense not in self.available_tenses:
            raise InvalidTenseError(
                f"Temps invalide: '{tense}'. Temps disponibles: {self.available_tenses}"
            )
        
        if person not in self.PERSONS:
            raise InvalidPersonError(
                f"Personne invalide: '{person}'. Personnes disponibles: {self.PERSONS}"
            )
    
    def _get_ending(
        self,
        verb_type: str,
        tense: str,
        negative: bool,
        relative: bool = False
    ) -> str:
        """Récupère la terminaison appropriée"""
        # Règles pour le type de verbe
        verb_rules = self.rules.get(verb_type, {})
        tense_rules = verb_rules.get(tense, {})
        
        if not tense_rules:
            raise InvalidTenseError(f"Règles non trouvées pour le temps: {tense}")
        
        # Sélectionner la terminaison
        if relative:
            ending_key = "relative_aff" if not negative else "relative_neg"
        else:
            ending_key = "aff" if not negative else "neg"
        
        ending = tense_rules.get(ending_key)
        if not ending:
            # Fallback à la terminaison normale
            ending = tense_rules.get("neg" if negative else "aff")
        
        return ending or ""
    
    def _get_pronoun(
        self,
        person: str,
        tense: str,
        negative: bool,
        relative: bool,
        contracted: bool
    ) -> str:
        """Récupère le pronom approprié"""
        # Déterminer le type de pronom à utiliser
        verb_rules = self.rules.get("ugol", {})
        tense_rules = verb_rules.get(tense, {})
        pronoun_type = tense_rules.get("pronoun_type", "continuous")
        
        if negative:
            pronoun_type = "simple"
        elif relative:
            return "ko"  # Pour les formes relatives
        
        # Récupérer le pronom
        pronouns = self.pronouns.get(pronoun_type, {})
        pronoun_info = pronouns.get(person)
        
        if not pronoun_info:
            raise InvalidPersonError(f"Pronom non trouvé pour: {person}")
        
        # Choisir entre forme normale et contractée
        if contracted and isinstance(pronoun_info, list) and len(pronoun_info) > 1:
            return pronoun_info[1]  # Forme contractée
        elif isinstance(pronoun_info, list):
            return pronoun_info[0]  # Première forme
        else:
            return pronoun_info  # Forme simple
    
    def _build_relative_form(
        self,
        pronoun: str,
        base: str,
        ending: str,
        tense: str,
        negative: bool
    ) -> str:
        """Construit une forme relative (ko...)"""
        if negative:
            return f"ko {pronoun} woni {base}{ending}"
        else:
            return f"ko {pronoun} {base}{ending}"
    
    def conjugate_all_tenses(
        self,
        verb: str,
        person: str = "first_singular",
        negative: bool = False
    ) -> Dict[str, str]:
        """
        Conjugue un verbe à tous les temps
        
        Args:
            verb: Verbe à conjuguer
            person: Personne grammaticale
            negative: Forme négative
            
        Returns:
            Dictionnaire temps -> forme conjuguée
        """
        results = {}
        
        for tense in self.available_tenses:
            try:
                conjugated = self.conjugate(verb, tense, person, negative)
                results[tense] = conjugated
            except Exception as e:
                results[tense] = f"Erreur: {str(e)}"
        
        return results
    
    def get_verb_details(self, verb: str) -> Dict[str, Any]:
        """Récupère les détails complets d'un verbe"""
        return self.parser.get_verb_info(verb)
    
    def get_available_tenses(self) -> List[str]:
        """Récupère la liste des temps disponibles"""
        return self.available_tenses
    
    def get_available_persons(self) -> List[str]:
        """Récupère la liste des personnes disponibles"""
        return self.PERSONS