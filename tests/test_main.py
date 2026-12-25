import pytest


def create_student(client, **overrides):
    data = {
        "nombre": "Ana Pérez",
        "email": "ana@example.com",
        "edad": 25,
    }
    data.update(overrides)
    return client.post("/estudiantes", json=data)

def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "CRUD API"}

def test_create_and_get_student(client):
    response = create_student(client)
    assert response.status_code == 201
    student = response.json()
    assert student["nombre"] == "Ana Pérez"
    assert student["email"] == "ana@example.com"
    assert student["edad"] == 25
    response = client.get(f"/estudiantes/{student['id']}")
    assert response.status_code == 200
    assert response.json() == student

def test_list_students(client):
    assert client.get("/estudiantes").json() == []
    first = create_student(client).json()
    second = create_student(client, nombre="Luis", email="luis@example.com").json()
    response = client.get("/estudiantes")
    assert response.status_code == 200
    assert response.json() == [first, second]

def test_delete_student(client):
    student = create_student(client).json()
    response = client.delete(f"/estudiantes/{student['id']}")
    assert response.status_code == 204
    assert client.get(f"/estudiantes/{student['id']}").status_code == 404

def test_missing_student_returns_404(client):
    assert client.get("/estudiantes/999").status_code == 404

def test_delete_missing_student_returns_404(client):
    assert client.delete("/estudiantes/999").status_code == 404

@pytest.mark.parametrize("overrides", [
    {"nombre": "Al"},
    {"email": "a@"},
    {"edad": -1},
    {"edad": "veinte"},
])
def test_invalid_student_returns_422(client, overrides):
    assert create_student(client, **overrides).status_code == 422
    assert client.get("/estudiantes").json() == []

@pytest.mark.parametrize("field", ["nombre", "email", "edad"])
def test_missing_field_returns_422(client, field):
    data = {"nombre": "Ana Pérez", "email": "ana@example.com", "edad": 25}
    del data[field]
    assert client.post("/estudiantes", json=data).status_code == 422

def test_update_student(client):
    student = create_student(client).json()
    data = {"nombre": "Ana García", "email": "ana.garcia@example.com", "edad": 26}
    response = client.put(f"/estudiantes/{student['id']}", json=data)
    assert response.status_code == 200
    assert response.json() == {"id": student["id"], **data}
    assert client.get(f"/estudiantes/{student['id']}").json() == {"id": student["id"], **data}    