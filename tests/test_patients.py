from sqlalchemy import func, select

from app.models import LabResult
from tests.conftest import TestingSessionLocal


def create_anu(client):
    response = client.post("/patients", json={"name": "Anu", "age": 30, "sex": "female"})
    assert response.status_code == 201
    return response.json()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_patient(client):
    patient = create_anu(client)
    assert patient["id"] > 0
    assert patient["name"] == "Anu"
    assert "created_at" in patient


def test_create_patient_with_invalid_data_returns_422(client):
    response = client.post("/patients", json={"name": "X", "age": -5, "sex": "other"})
    assert response.status_code == 422


def test_get_missing_patient_returns_404(client):
    response = client.get("/patients/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Patient not found"


def test_list_patients(client):
    create_anu(client)
    client.post("/patients", json={"name": "Ravi", "age": 45, "sex": "male"})
    response = client.get("/patients")
    assert response.status_code == 200
    assert [p["name"] for p in response.json()] == ["Anu", "Ravi"]


def test_update_patient_changes_only_sent_fields(client):
    patient = create_anu(client)
    response = client.patch(f"/patients/{patient['id']}", json={"age": 31})
    assert response.status_code == 200
    assert response.json()["age"] == 31
    assert response.json()["name"] == "Anu"


def test_add_lab_result_and_read_history(client):
    patient = create_anu(client)
    response = client.post(
        f"/patients/{patient['id']}/lab-results",
        json={"glucose": 130, "fasting": True},
    )
    assert response.status_code == 201

    detail = client.get(f"/patients/{patient['id']}").json()
    assert len(detail["lab_results"]) == 1
    assert detail["lab_results"][0]["glucose"] == 130


def test_delete_patient_also_deletes_lab_results(client):
    patient = create_anu(client)
    client.post(f"/patients/{patient['id']}/lab-results", json={"glucose": 130})

    response = client.delete(f"/patients/{patient['id']}")
    assert response.status_code == 204
    assert client.get(f"/patients/{patient['id']}").status_code == 404

    with TestingSessionLocal() as db:
        assert db.scalar(select(func.count()).select_from(LabResult)) == 0