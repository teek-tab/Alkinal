import pytest
from fastapi.testclient import TestClient
from alkinal.main import app


client = TestClient(app)


class TestHealthEndpoints:
    """Tests pour les endpoints de santé"""
    
    def test_health_check(self):
        """Teste l'endpoint de santé"""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "status" in data
        assert "version" in data
        assert "uptime" in data
        assert data["status"] == "healthy"
    
    def test_root_endpoint(self):
        """Teste l'endpoint racine"""
        response = client.get("/")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "message" in data
        assert "version" in data
        assert "docs_url" in data


class TestConjugationEndpoints:
    """Tests pour les endpoints de conjugaison"""
    
    def test_conjugate_basic(self):
        """Teste la conjugaison basique"""
        payload = {
            "verb": "windugol",
            "tense": "present_habitual",
            "person": "first_singular"
        }
        
        response = client.post("/api/v1/conjugate", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "conjugated" in data
        assert "base" in data
        assert "verb_type" in data
        assert data["verb_type"] == "ugol"
        assert data["base"] == "wind"
    
    def test_conjugate_negative(self):
        """Teste la conjugaison négative"""
        payload = {
            "verb": "windugol",
            "tense": "present_habitual",
            "person": "first_singular",
            "negative": True
        }
        
        response = client.post("/api/v1/conjugate", json=payload)
        
        assert response.status_code == 200
        data = response.json()
        
        assert "conjugated" in data
        assert data["negative"] is True
    
    def test_conjugate_invalid_verb(self):
        """Teste avec un verbe invalide"""
        payload = {
            "verb": "invalidverb",
            "tense": "present_habitual",
            "person": "first_singular"
        }
        
        response = client.post("/api/v1/conjugate", json=payload)
        
        assert response.status_code == 400
        data = response.json()
        
        assert "error" in data
        assert "code" in data
    
    def test_conjugate_invalid_tense(self):
        """Teste avec un temps invalide"""
        payload = {
            "verb": "windugol",
            "tense": "invalid_tense",
            "person": "first_singular"
        }
        
        response = client.post("/api/v1/conjugate", json=payload)
        
        assert response.status_code == 400
        data = response.json()
        
        assert "error" in data
        assert "code" in data
    
    def test_get_all_conjugations(self):
        """Teste la récupération de toutes les conjugaisons"""
        response = client.get("/api/v1/conjugate/windugol/all")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "verb" in data
        assert "conjugations" in data
        assert data["verb"] == "windugol"
        assert isinstance(data["conjugations"], dict)
        assert len(data["conjugations"]) > 0
    
    def test_get_verb_info(self):
        """Teste la récupération des informations d'un verbe"""
        response = client.get("/api/v1/conjugate/windugol/info")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "infinitive" in data
        assert "base" in data
        assert "verb_type" in data
        assert data["infinitive"] == "windugol"
        assert data["base"] == "wind"
    
    def test_validate_verb(self):
        """Teste la validation d'un verbe"""
        response = client.post("/api/v1/conjugate/validate?verb=windugol")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "valid" in data
        assert "verb" in data
        assert data["valid"] is True
        assert data["verb"] == "windugol"
    
    def test_get_available_tenses(self):
        """Teste la récupération des temps disponibles"""
        response = client.get("/api/v1/conjugate/tenses")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "tenses" in data
        assert "count" in data
        assert isinstance(data["tenses"], list)
        assert data["count"] > 0
    
    def test_get_available_persons(self):
        """Teste la récupération des personnes disponibles"""
        response = client.get("/api/v1/conjugate/persons")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "persons" in data
        assert "count" in data
        assert isinstance(data["persons"], list)
        assert data["count"] == 7


class TestVerbsEndpoints:
    """Tests pour les endpoints de verbes"""
    
    def test_list_verbs(self):
        """Teste la liste des verbes"""
        response = client.get("/api/v1/verbs")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "verbs" in data
        assert "total" in data
        assert "limit" in data
        assert "offset" in data
        assert isinstance(data["verbs"], dict)
    
    def test_list_verbs_with_limit(self):
        """Teste la liste avec limite"""
        response = client.get("/api/v1/verbs?limit=5")
        
        assert response.status_code == 200
        data = response.json()
        
        assert len(data["verbs"]) <= 5
        assert data["limit"] == 5
    
    def test_list_verbs_with_search(self):
        """Teste la liste avec recherche"""
        response = client.get("/api/v1/verbs?search=wind")
        
        assert response.status_code == 200
        data = response.json()
        
        # Devrait trouver au moins windugol
        assert "windugol" in data["verbs"]
    
    def test_get_verb_types(self):
        """Teste les statistiques par type"""
        response = client.get("/api/v1/verbs/types")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "types" in data
        assert "total" in data
        assert isinstance(data["types"], dict)
    
    def test_get_random_verb(self):
        """Teste la récupération aléatoire"""
        response = client.get("/api/v1/verbs/random?count=3")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "verbs" in data
        assert "count" in data
        assert len(data["verbs"]) <= 3
    
    def test_count_verbs(self):
        """Teste le comptage des verbes"""
        response = client.get("/api/v1/verbs/count")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "total_verbs" in data
        assert "regular_verbs" in data
        assert "irregular_verbs" in data


class TestErrorHandling:
    """Tests pour la gestion des erreurs"""
    
    def test_404_not_found(self):
        """Teste les routes non trouvées"""
        response = client.get("/non_existent_route")
        
        assert response.status_code == 404
    
    def test_validation_error(self):
        """Teste les erreurs de validation"""
        # Requête invalide (verb trop court)
        payload = {
            "verb": "a",  # Trop court
            "tense": "present_habitual",
            "person": "first_singular"
        }
        
        response = client.post("/api/v1/conjugate", json=payload)
        
        assert response.status_code == 422  # Unprocessable Entity
        data = response.json()
        
        assert "error" in data
        assert "detail" in data
    
    def test_method_not_allowed(self):
        """Teste les méthodes non autorisées"""
        response = client.put("/api/v1/conjugate")
        
        assert response.status_code == 405  # Method Not Allowed


class TestDocumentation:
    """Tests pour la documentation"""
    
    def test_openapi_schema(self):
        """Teste le schéma OpenAPI"""
        response = client.get("/openapi.json")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "openapi" in data
        assert "info" in data
        assert "paths" in data
    
    def test_swagger_ui(self):
        """Teste l'interface Swagger UI"""
        response = client.get("/docs")
        
        assert response.status_code == 200
        # Devrait retourner du HTML
        assert "text/html" in response.headers["content-type"]
    
    def test_redoc(self):
        """Teste l'interface ReDoc"""
        response = client.get("/redoc")
        
        assert response.status_code == 200
        # Devrait retourner du HTML
        assert "text/html" in response.headers["content-type"]


class TestCORS:
    """Tests pour CORS"""
    
    def test_cors_headers(self):
        """Teste les headers CORS"""
        response = client.options(
            "/api/v1/conjugate",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "POST"
            }
        )
        
        # Les pré-requêtes CORS devraient être gérées
        assert response.status_code in [200, 204]
        
        # Vérifier les headers CORS
        cors_headers = [
            "access-control-allow-origin",
            "access-control-allow-methods",
            "access-control-allow-headers"
        ]
        
        for header in cors_headers:
            assert header in response.headers


class TestPerformanceAPI:
    """Tests de performance de l'API"""
    
    def test_response_time(self):
        """Teste le temps de réponse"""
        import time
        
        payload = {
            "verb": "windugol",
            "tense": "present_habitual",
            "person": "first_singular"
        }
        
        start_time = time.time()
        response = client.post("/api/v1/conjugate", json=payload)
        end_time = time.time()
        
        response_time = end_time - start_time
        
        assert response.status_code == 200
        # Doit répondre en moins de 500ms
        assert response_time < 0.5, f"Temps de réponse trop lent: {response_time}s"