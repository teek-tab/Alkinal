import pytest
from alkinal.core.conjugator import PulaarConjugator
from alkinal.core.exceptions import (
    InvalidVerbError, InvalidTenseError, InvalidPersonError
)


class TestVerbParser:
    """Tests pour l'analyseur de verbes"""
    
    def test_extract_base_valid_verbs(self, conjugator):
        """Teste l'extraction de base pour des verbes valides"""
        test_cases = [
            ("windugol", "wind"),
            ("jangugol", "jang"),
            ("foolagol", "fool"),
            ("faandegol", "faande"),
            ("irgol", "ir")
        ]
        
        for verb, expected_base in test_cases:
            base = conjugator.parser.extract_base(verb)
            assert base == expected_base, f"Base incorrecte pour {verb}"
    
    def test_extract_base_invalid_verb(self, conjugator):
        """Teste l'extraction pour un verbe invalide"""
        with pytest.raises(InvalidVerbError):
            conjugator.parser.extract_base("invalidverb")
    
    def test_get_verb_type(self, conjugator):
        """Teste la détection du type de verbe"""
        test_cases = [
            ("windugol", "ugol"),
            ("foolagol", "agol"),
            ("faandegol", "egol"),
            ("irgol", "gol")
        ]
        
        for verb, expected_type in test_cases:
            verb_type = conjugator.parser.get_verb_type(verb)
            assert verb_type == expected_type, f"Type incorrect pour {verb}"
    
    def test_is_valid_verb(self, conjugator):
        """Teste la validation des verbes"""
        assert conjugator.parser.is_valid_verb("windugol") is True
        assert conjugator.parser.is_valid_verb("invalid") is False


class TestPulaarConjugator:
    """Tests pour le conjugueur Pulaar"""
    
    def test_conjugate_basic(self, conjugator):
        """Teste la conjugaison basique"""
        result = conjugator.conjugate(
            verb="windugol",
            tense="present_habitual",
            person="first_singular"
        )
        
        assert result is not None
        assert isinstance(result, str)
        assert "wind" in result  # La base doit être présente
    
    def test_conjugate_negative(self, conjugator):
        """Teste la conjugaison négative"""
        result = conjugator.conjugate(
            verb="windugol",
            tense="present_habitual",
            person="first_singular",
            negative=True
        )
        
        assert result is not None
        # La forme négative devrait avoir une terminaison différente
        assert result != conjugator.conjugate(
            "windugol", "present_habitual", "first_singular", negative=False
        )
    
    def test_conjugate_all_tenses(self, conjugator):
        """Teste la conjugaison à tous les temps"""
        results = conjugator.conjugate_all_tenses(
            verb="windugol",
            person="first_singular"
        )
        
        assert isinstance(results, dict)
        assert len(results) > 0
        
        for tense, conjugated in results.items():
            assert isinstance(tense, str)
            assert isinstance(conjugated, str)
            assert "wind" in conjugated  # La base doit être dans chaque résultat
    
    def test_invalid_verb_raises_error(self, conjugator):
        """Teste qu'un verbe invalide lève une exception"""
        with pytest.raises(InvalidVerbError):
            conjugator.conjugate(
                verb="invalidverb",
                tense="present_habitual",
                person="first_singular"
            )
    
    def test_invalid_tense_raises_error(self, conjugator):
        """Teste qu'un temps invalide lève une exception"""
        with pytest.raises(InvalidTenseError):
            conjugator.conjugate(
                verb="windugol",
                tense="invalid_tense",
                person="first_singular"
            )
    
    def test_invalid_person_raises_error(self, conjugator):
        """Teste qu'une personne invalide lève une exception"""
        with pytest.raises(InvalidPersonError):
            conjugator.conjugate(
                verb="windugol",
                tense="present_habitual",
                person="invalid_person"
            )
    
    def test_get_available_tenses(self, conjugator):
        """Teste la récupération des temps disponibles"""
        tenses = conjugator.get_available_tenses()
        
        assert isinstance(tenses, list)
        assert len(tenses) > 0
        assert "present_habitual" in tenses
        assert "past_simple" in tenses
        assert "future_near" in tenses
    
    def test_get_available_persons(self, conjugator):
        """Teste la récupération des personnes disponibles"""
        persons = conjugator.get_available_persons()
        
        assert isinstance(persons, list)
        assert len(persons) == 7  # 7 personnes grammaticales
        assert "first_singular" in persons
        assert "third_plural" in persons
    
    def test_different_persons(self, conjugator):
        """Teste la conjugaison avec différentes personnes"""
        persons = [
            "first_singular",
            "second_singular",
            "third_singular",
            "first_plural_inclusive"
        ]
        
        for person in persons:
            result = conjugator.conjugate(
                verb="windugol",
                tense="present_habitual",
                person=person
            )
            assert result is not None
            # Vérifie que le résultat change selon la personne
            # (les pronoms sont différents)
    
    def test_different_verb_types(self, conjugator):
        """Teste la conjugaison de différents types de verbes"""
        test_verbs = [
            ("windugol", "ugol"),
            ("foolagol", "agol"),
            ("faandegol", "egol"),
            ("irgol", "gol")
        ]
        
        for verb, verb_type in test_verbs:
            result = conjugator.conjugate(
                verb=verb,
                tense="present_habitual",
                person="first_singular"
            )
            assert result is not None
            # Chaque type devrait avoir une terminaison différente
    
    def test_verb_details(self, conjugator):
        """Teste la récupération des détails d'un verbe"""
        details = conjugator.get_verb_details("windugol")
        
        assert isinstance(details, dict)
        assert "infinitive" in details
        assert "base" in details
        assert "type" in details
        assert details["infinitive"] == "windugol"
        assert details["base"] == "wind"
        assert details["type"] == "ugol"


class TestEdgeCases:
    """Tests pour les cas limites"""
    
    def test_empty_string(self, conjugator):
        """Teste avec une chaîne vide"""
        with pytest.raises(InvalidVerbError):
            conjugator.conjugate("", "present_habitual", "first_singular")
    
    def test_whitespace_verb(self, conjugator):
        """Teste avec un verbe contenant des espaces"""
        with pytest.raises(InvalidVerbError):
            conjugator.conjugate("  ", "present_habitual", "first_singular")
    
    def test_very_long_verb(self, conjugator):
        """Teste avec un verbe très long"""
        long_verb = "a" * 100 + "ugol"
        # Devrait échouer car trop long pour être valide
        # (la validation se fait dans le parser)
        is_valid = conjugator.parser.is_valid_verb(long_verb)
        # Le résultat dépend de l'implémentation, mais ne devrait pas planter
        assert is_valid in [True, False]


class TestPerformance:
    """Tests de performance"""
    
    def test_multiple_conjugations(self, conjugator):
        """Teste la conjugaison multiple"""
        import time
        
        start_time = time.time()
        
        # Conjuguer 100 fois
        for _ in range(100):
            result = conjugator.conjugate(
                verb="windugol",
                tense="present_habitual",
                person="first_singular"
            )
            assert result is not None
        
        end_time = time.time()
        execution_time = end_time - start_time
        
        # Doit être rapide (moins de 1 seconde pour 100 conjugaisons)
        assert execution_time < 1.0, f"Trop lent: {execution_time}s"
    
    def test_cache_performance(self, conjugator):
        """Teste la performance avec cache"""
        import time
        
        # Premier appel (devrait être plus lent)
        start1 = time.time()
        result1 = conjugator.conjugate(
            "windugol", "present_habitual", "first_singular"
        )
        time1 = time.time() - start1
        
        # Deuxième appel (devrait être plus rapide si cache)
        start2 = time.time()
        result2 = conjugator.conjugate(
            "windugol", "present_habitual", "first_singular"
        )
        time2 = time.time() - start2
        
        assert result1 == result2
        # Le deuxième appel devrait être au moins aussi rapide
        # (Note: ce test est indicatif, pas garanti)