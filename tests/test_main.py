import os
os.environ["DATABASE_URL"] = "sqlite:///./test_ci.db"
os.environ["REDIS_URL"] = "redis://localhost:6379/0"
os.environ["SECRET_KEY"] = "test-secret-key"

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db
from app.celery_app import process_new_note_task

# Отключаем реальную отправку в Redis во время автотестов
process_new_note_task.delay = lambda *args, **kwargs: None

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_ci.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.drop_all(bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_register_login_and_rbac():
    reg_res = client.post(
        "/auth/register",
        json={"email": "student@example.com", "password": "password123", "role": "user"},
    )
    assert reg_res.status_code == 201
    assert reg_res.json()["email"] == "student@example.com"

    login_res = client.post(
        "/auth/login",
        data={"username": "student@example.com", "password": "password123"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    forbidden_res = client.get("/auth/users", headers=headers)
    assert forbidden_res.status_code == 403

def test_create_category_and_note():
    client.post(
        "/auth/register",
        json={"email": "noteuser@example.com", "password": "password123", "role": "user"},
    )
    login_res = client.post(
        "/auth/login",
        data={"username": "noteuser@example.com", "password": "password123"},
    )
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    cat_res = client.post("/categories/", json={"name": "Учёба"}, headers=headers)
    assert cat_res.status_code == 201
    category_id = cat_res.json()["id"]

    note_res = client.post(
        "/notes/",
        json={
            "title": "Подготовка к КТ6",
            "content": "Сдать финальный проект по FastAPI",
            "category_id": category_id,
        },
        headers=headers,
    )
    assert note_res.status_code == 201
    assert note_res.json()["title"] == "Подготовка к КТ6"
    assert note_res.json()["category_id"] == category_id
