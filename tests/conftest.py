import pytest
import sys
from pathlib import Path

# Ajouter le chemin src au PYTHONPATH
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

from alkinal.services.conjugation_service import ConjugationService
from alkinal.core.conjugator import PulaarConjugator


@pytest.fixture
def conjugation_service():
    """Service de conjugaison pour les tests"""
    data_dir = Path(__file__).parent.parent / "src" / "alkinal" / "data"
    return ConjugationService(data_dir)


@pytest.fixture
def conjugator():
    """Conjugueur pour les tests unitaires"""
    data_dir = Path(__file__).parent.parent / "src" / "alkinal" / "data"
    return PulaarConjugator(data_dir)


@pytest.fixture
def test_verbs():
    """Liste de verbes de test"""
    return [
        "windugol",
        "jangugol",
        "yiyugol",
        "faandugol",
        "foolagol",
        "faandegol",
        "irgol"
    ]


@pytest.fixture
def test_tenses():
    """Liste de temps de test"""
    return [
        "present_habitual",
        "present_accomplished",
        "past_simple",
        "future_near"
    ]


@pytest.fixture
def test_person():
    """Personne de test par défaut"""
    return "first_singular"