import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool
from marketplace.app import Base, Settings, create_app


@pytest.fixture
def client():
    engine = create_engine('sqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    app = create_app(Settings('unused', 'https://identity.example', 'authenticated',
        'https://identity.example/jwks'), engine=engine)
    with TestClient(app) as client:
        yield client, app


def login(app, user):
    app.dependency_overrides[app.state.identity_dependency] = lambda: user


def test_identity_and_owner_isolation(client):
    api, app = client
    payload = {'name': 'Researcher', 'role': 'Research', 'instructions': 'Private operating rules'}
    assert api.post('/api/v1/me/agents', json=payload).status_code == 401
    login(app, 'alice')
    created = api.post('/api/v1/me/agents', json=payload)
    assert created.status_code == 201
    agent_id = created.json()['id']
    assert api.get('/api/v1/agents').json() == []
    login(app, 'bob')
    assert api.get('/api/v1/me/agents').json() == []
    assert api.put(f'/api/v1/me/agents/{agent_id}', json=payload).status_code == 404
    assert api.patch(f'/api/v1/me/agents/{agent_id}/publication', json={'published': True}).status_code == 404
    login(app, 'alice')
    assert api.patch(f'/api/v1/me/agents/{agent_id}/publication', json={'published': True}).status_code == 200
    public = api.get('/api/v1/agents').json()
    assert len(public) == 1
    assert 'instructions' not in public[0] and 'owner_id' not in public[0]
    assert api.get('/api/v1/agents?q=missing').json() == []
    assert api.get('/api/v1/agents?limit=101').status_code == 422
    assert api.get('/api/v1/agents?q=%').json() == []


def test_validation_and_health(client):
    api, app = client
    login(app, 'alice')
    assert api.post('/api/v1/me/agents', json={'name':' ', 'role':'test', 'instructions':'test'}).status_code == 422
    assert api.post('/api/v1/me/agents', json={'name':'X', 'role':'test', 'instructions':'test', 'owner_id':'bob'}).status_code == 422
    assert api.get('/health/ready').status_code == 200
    assert api.get('/health/live').headers['cache-control'] == 'no-store'


def test_startup_fails_without_config(monkeypatch):
    monkeypatch.delenv('MARKETPLACE_DATABASE_URL', raising=False)
    with pytest.raises(RuntimeError):
        Settings.from_env()


def test_malformed_token_rejected(client):
    api, app = client
    assert api.get('/api/v1/me/agents', headers={'Authorization':'Bearer invalid'}).status_code == 401


def test_verified_identity_and_token_constraints(client, monkeypatch):
    import time
    import jwt
    from cryptography.hazmat.primitives.asymmetric import rsa
    from types import SimpleNamespace
    api, app = client
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    monkeypatch.setattr('marketplace.app.PyJWKClient.get_signing_key_from_jwt',
        lambda self, token: SimpleNamespace(key=key.public_key()))
    claims = {'sub':'alice', 'iss':'https://identity.example', 'aud':'authenticated',
        'iat':int(time.time()), 'exp':int(time.time()) + 60}
    def request(changes):
        token = jwt.encode(claims | changes, key, algorithm='RS256')
        return api.get('/api/v1/me/agents', headers={'Authorization':f'Bearer {token}'})
    assert request({}).status_code == 200
    assert request({'exp':int(time.time()) - 1}).status_code == 401
    assert request({'aud':'other-app'}).status_code == 401
    assert request({'iss':'https://other.example'}).status_code == 401
