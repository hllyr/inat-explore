from fastapi.testclient import TestClient
from api import app

client = TestClient(app)

def test_get_species():
    response = client.get("/species/Erithacus rubecula")
    assert response.status_code == 200 
    assert response.json()["taxon_class"] == "Aves"

def test_unknown_species_returns_404():
    response = client.get("/species/Erithacus rubecola")
    assert response.status_code == 404 