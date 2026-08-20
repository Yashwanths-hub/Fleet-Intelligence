"""
CAT SRIP — Backend Test Suite
Uses pytest + httpx.AsyncClient with an in-memory SQLite DB.
Covers: auth, health, equipment, rentals endpoints.
"""
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# ── In-memory SQLite for tests ─────────────────────────────
TEST_DB_URL = "sqlite:///./test_cat_srip.db"

engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
)
TestSessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


# ── Override DB dependency ─────────────────────────────────
def override_get_db():
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture(scope="session", autouse=True)
def setup_db():
    """Create all tables, seed demo users, yield, then drop everything."""
    from app.models import Base
    from app.core.database import get_db
    from app.main import app
    from app.api.v1.auth import seed_demo

    Base.metadata.create_all(bind=engine)
    app.dependency_overrides[get_db] = override_get_db

    db = TestSessionLocal()
    try:
        seed_demo(db)
    finally:
        db.close()

    yield

    Base.metadata.drop_all(bind=engine)
    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def client():
    from app.main import app
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac


# ─────────────────────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────────────────────

async def _login(client: AsyncClient, email: str, password: str = "CatPass123!") -> dict:
    """Log in and return the full token response dict."""
    res = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert res.status_code == 200, f"Login failed for {email}: {res.text}"
    return res.json()


async def _auth_headers(client: AsyncClient, email: str) -> dict:
    data = await _login(client, email)
    return {"Authorization": f"Bearer {data['access_token']}"}


# ─────────────────────────────────────────────────────────────
# 1. Health
# ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_health_endpoint(client):
    """Health endpoint should return 200 with a status field."""
    res = await client.get("/api/v1/health")
    assert res.status_code == 200
    body = res.json()
    assert "status" in body
    assert body["version"] == "0.1.0"
    assert "services" in body


# ─────────────────────────────────────────────────────────────
# 2. Auth — Login
# ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_login_success_business_manager(client):
    res = await client.post(
        "/api/v1/auth/login",
        json={"email": "manager@cat.com", "password": "CatPass123!"},
    )
    assert res.status_code == 200
    body = res.json()
    assert "access_token" in body
    assert "refresh_token" in body
    assert body["token_type"] == "bearer"
    assert body["role"] == "business_manager"


@pytest.mark.asyncio
async def test_login_success_dealer(client):
    res = await client.post(
        "/api/v1/auth/login",
        json={"email": "dealer@cat.com", "password": "CatPass123!"},
    )
    assert res.status_code == 200
    assert res.json()["role"] == "dealer"


@pytest.mark.asyncio
async def test_login_success_field_operator(client):
    res = await client.post(
        "/api/v1/auth/login",
        json={"email": "operator@cat.com", "password": "CatPass123!"},
    )
    assert res.status_code == 200
    assert res.json()["role"] == "field_operator"


@pytest.mark.asyncio
async def test_login_success_analyst(client):
    res = await client.post(
        "/api/v1/auth/login",
        json={"email": "analyst@cat.com", "password": "CatPass123!"},
    )
    assert res.status_code == 200
    assert res.json()["role"] == "analyst"


@pytest.mark.asyncio
async def test_login_wrong_password(client):
    res = await client.post(
        "/api/v1/auth/login",
        json={"email": "manager@cat.com", "password": "WrongPassword!"},
    )
    assert res.status_code == 401
    assert "Incorrect" in res.json()["detail"]


@pytest.mark.asyncio
async def test_login_unknown_email(client):
    res = await client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@cat.com", "password": "CatPass123!"},
    )
    assert res.status_code == 401


@pytest.mark.asyncio
async def test_login_invalid_email_format(client):
    """Pydantic should reject malformed email at schema level."""
    res = await client.post(
        "/api/v1/auth/login",
        json={"email": "not-an-email", "password": "CatPass123!"},
    )
    assert res.status_code == 422


# ─────────────────────────────────────────────────────────────
# 3. Auth — /me profile
# ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_get_me_returns_profile(client):
    headers = await _auth_headers(client, "manager@cat.com")
    res = await client.get("/api/v1/auth/me", headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert body["email"] == "manager@cat.com"
    assert body["role"] == "business_manager"
    assert body["is_active"] is True
    assert "id" in body


@pytest.mark.asyncio
async def test_get_me_unauthenticated(client):
    res = await client.get("/api/v1/auth/me")
    assert res.status_code == 403  # HTTPBearer returns 403 when no token


@pytest.mark.asyncio
async def test_get_me_bad_token(client):
    res = await client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer this.is.invalid"},
    )
    assert res.status_code == 401


# ─────────────────────────────────────────────────────────────
# 4. Auth — Token refresh
# ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_token_refresh(client):
    tokens = await _login(client, "analyst@cat.com")
    res = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["refresh_token"]},
    )
    assert res.status_code == 200
    body = res.json()
    assert "access_token" in body
    assert body["role"] == "analyst"


@pytest.mark.asyncio
async def test_token_refresh_with_access_token_fails(client):
    """Passing an access token where a refresh token is expected should be rejected."""
    tokens = await _login(client, "analyst@cat.com")
    res = await client.post(
        "/api/v1/auth/refresh",
        json={"refresh_token": tokens["access_token"]},   # wrong token type
    )
    assert res.status_code == 401


# ─────────────────────────────────────────────────────────────
# 5. Auth — Logout
# ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_logout(client):
    headers = await _auth_headers(client, "dealer@cat.com")
    res = await client.post("/api/v1/auth/logout", headers=headers)
    assert res.status_code == 204


@pytest.mark.asyncio
async def test_logout_unauthenticated(client):
    res = await client.post("/api/v1/auth/logout")
    assert res.status_code == 403


# ─────────────────────────────────────────────────────────────
# 6. Equipment — list & detail
# ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_list_equipment_authenticated(client):
    headers = await _auth_headers(client, "manager@cat.com")
    res = await client.get("/api/v1/equipment", headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert isinstance(body, list)
    # Seed data creates 3 equipment items
    assert len(body) >= 3


@pytest.mark.asyncio
async def test_list_equipment_unauthenticated(client):
    res = await client.get("/api/v1/equipment")
    assert res.status_code == 403


@pytest.mark.asyncio
async def test_list_equipment_status_filter(client):
    headers = await _auth_headers(client, "manager@cat.com")
    res = await client.get("/api/v1/equipment?status=available", headers=headers)
    assert res.status_code == 200
    body = res.json()
    assert all(eq["status"] == "available" for eq in body)


@pytest.mark.asyncio
async def test_create_equipment_as_manager(client):
    headers = await _auth_headers(client, "manager@cat.com")
    payload = {
        "cat_serial_number": "TEST-UNIT-99999",
        "model": "CAT Test Model",
        "category": "excavator",
        "year_manufactured": 2024,
    }
    res = await client.post("/api/v1/equipment", json=payload, headers=headers)
    assert res.status_code == 201
    body = res.json()
    assert body["cat_serial_number"] == "TEST-UNIT-99999"
    assert body["status"] == "available"


@pytest.mark.asyncio
async def test_create_equipment_duplicate_serial(client):
    headers = await _auth_headers(client, "manager@cat.com")
    payload = {
        "cat_serial_number": "CAT-320-EX-00101",   # already seeded
        "model": "Duplicate",
        "category": "excavator",
        "year_manufactured": 2023,
    }
    res = await client.post("/api/v1/equipment", json=payload, headers=headers)
    assert res.status_code == 400


@pytest.mark.asyncio
async def test_create_equipment_forbidden_for_dealer(client):
    """Dealer should not be able to create equipment."""
    headers = await _auth_headers(client, "dealer@cat.com")
    payload = {
        "cat_serial_number": "DEALER-SHOULD-FAIL",
        "model": "X",
        "category": "excavator",
        "year_manufactured": 2024,
    }
    res = await client.post("/api/v1/equipment", json=payload, headers=headers)
    assert res.status_code == 403


@pytest.mark.asyncio
async def test_get_equipment_detail(client):
    headers = await _auth_headers(client, "manager@cat.com")
    # First, list to get a real ID
    list_res = await client.get("/api/v1/equipment", headers=headers)
    eq_id = list_res.json()[0]["id"]
    res = await client.get(f"/api/v1/equipment/{eq_id}", headers=headers)
    assert res.status_code == 200
    assert res.json()["id"] == eq_id


@pytest.mark.asyncio
async def test_get_equipment_detail_not_found(client):
    headers = await _auth_headers(client, "manager@cat.com")
    res = await client.get(
        "/api/v1/equipment/00000000-0000-0000-0000-000000000000",
        headers=headers,
    )
    assert res.status_code == 404


# ─────────────────────────────────────────────────────────────
# 7. Equipment — update & delete (manager only)
# ─────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_update_equipment_as_manager(client):
    headers = await _auth_headers(client, "manager@cat.com")
    list_res = await client.get("/api/v1/equipment", headers=headers)
    eq_id = list_res.json()[0]["id"]
    res = await client.patch(
        f"/api/v1/equipment/{eq_id}",
        json={"fuel_level": 50.0},
        headers=headers,
    )
    assert res.status_code == 200
    assert res.json()["fuel_level"] == 50.0


@pytest.mark.asyncio
async def test_update_equipment_forbidden_for_operator(client):
    headers_manager = await _auth_headers(client, "manager@cat.com")
    list_res = await client.get("/api/v1/equipment", headers=headers_manager)
    eq_id = list_res.json()[0]["id"]
    headers_op = await _auth_headers(client, "operator@cat.com")
    res = await client.patch(
        f"/api/v1/equipment/{eq_id}",
        json={"fuel_level": 10.0},
        headers=headers_op,
    )
    assert res.status_code == 403


@pytest.mark.asyncio
async def test_soft_delete_equipment(client):
    """Create, then soft-delete an equipment item."""
    headers = await _auth_headers(client, "manager@cat.com")
    create_res = await client.post(
        "/api/v1/equipment",
        json={
            "cat_serial_number": "DELETE-ME-00001",
            "model": "Temp Unit",
            "category": "bulldozer",
            "year_manufactured": 2022,
        },
        headers=headers,
    )
    eq_id = create_res.json()["id"]

    del_res = await client.delete(f"/api/v1/equipment/{eq_id}", headers=headers)
    assert del_res.status_code == 204

    # Should no longer be visible
    get_res = await client.get(f"/api/v1/equipment/{eq_id}", headers=headers)
    assert get_res.status_code == 404
