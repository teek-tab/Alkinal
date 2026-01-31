from typing import Generator
from fastapi import Depends
from ..services.conjugation_service import ConjugationService
from pathlib import Path


def get_conjugation_service() -> Generator[ConjugationService, None, None]:
    """
    Dépendance pour le service de conjugaison
    
    Returns:
        Instance du service de conjugaison
    """
    # Chemin vers les données
    data_dir = Path(__file__).parent.parent / "data"
    
    # Créer et retourner le service
    service = ConjugationService(data_dir)
    try:
        yield service
    finally:
        # Nettoyage si nécessaire
        pass