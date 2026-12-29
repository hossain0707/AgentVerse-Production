"""Marketplace foundation with externally issued identity and owner-scoped writes."""
import os
import uuid
from contextlib import asynccontextmanager
from dataclasses import dataclass

import jwt
from fastapi import Depends, FastAPI, Header, HTTPException, Query
from jwt import PyJWKClient
from pydantic import BaseModel, Field
from sqlalchemy import Boolean, String, Text, create_engine, select, text
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


@dataclass(frozen=True)
class Settings:
    database_url: str
    issuer: str
    audience: str
    jwks_url: str

    @classmethod
    def from_env(cls):
        values = [os.environ.get(k, '') for k in (
            'MARKETPLACE_DATABASE_URL', 'MARKETPLACE_JWT_ISSUER',
            'MARKETPLACE_JWT_AUDIENCE', 'MARKETPLACE_JWKS_URL')]
        if not all(values):
            raise RuntimeError('All MARKETPLACE database and identity settings are required')
        if not values[0].startswith('postgresql+psycopg://'):
            raise RuntimeError('Production requires PostgreSQL with psycopg')
        if not values[1].startswith('https://') or not values[3].startswith('https://'):
            raise RuntimeError('Identity issuer and JWKS endpoint must use HTTPS')
        return cls(*values)


class Base(DeclarativeBase):
    pass


class Agent(Base):
    __tablename__ = 'marketplace_agents'
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    owner_id: Mapped[str] = mapped_column(String(128), index=True)
    name: Mapped[str] = mapped_column(String(100))
    role: Mapped[str] = mapped_column(String(120))
    description: Mapped[str] = mapped_column(Text)
    instructions: Mapped[str] = mapped_column(Text)
    published: Mapped[bool] = mapped_column(Boolean, default=False, index=True)


class AgentInput(BaseModel):
    model_config = {'extra': 'forbid', 'str_strip_whitespace': True}
    name: str = Field(min_length=1, max_length=100)
    role: str = Field(min_length=1, max_length=120)
    description: str = Field(default='', max_length=4000)
    instructions: str = Field(min_length=1, max_length=16000)


class Publication(BaseModel):
    model_config = {'extra': 'forbid'}
    published: bool


class PublicAgent(BaseModel):
    model_config = {'from_attributes': True}
    id: str
    name: str
    role: str
    description: str


class PrivateAgent(PublicAgent):
    instructions: str
    published: bool


def create_app(settings: Settings | None = None, *, engine=None):
    settings = settings or Settings.from_env()
    database = engine if engine is not None else create_engine(
        settings.database_url, pool_pre_ping=True, pool_size=5, max_overflow=5)
    keys = PyJWKClient(settings.jwks_url, cache_keys=True)

    @asynccontextmanager
    async def lifespan(app):
        yield
        database.dispose()

    app = FastAPI(title='AgentVerse Marketplace API', version='0.1.0', lifespan=lifespan)

    def session():
        with Session(database) as value:
            yield value

    def identity(authorization: str | None = Header(default=None)):
        if not authorization or not authorization.startswith('Bearer '):
            raise HTTPException(401, 'Authentication required', headers={'WWW-Authenticate': 'Bearer'})
        token = authorization[7:]
        try:
            signing_key = keys.get_signing_key_from_jwt(token)
            claims = jwt.decode(token, signing_key.key, algorithms=['RS256', 'ES256'],
                audience=settings.audience, issuer=settings.issuer,
                options={'require': ['exp', 'iat', 'sub', 'iss', 'aud']})
            subject = claims['sub']
            if not isinstance(subject, str) or not subject or len(subject) > 128:
                raise ValueError('Invalid subject')
            return subject
        except jwt.PyJWKClientConnectionError:
            raise HTTPException(503, 'Identity provider unavailable')
        except (jwt.PyJWTError, ValueError, TypeError):
            raise HTTPException(401, 'Invalid access token', headers={'WWW-Authenticate': 'Bearer'})

    app.state.identity_dependency = identity

    def owned(agent_id, owner, db):
        agent = db.scalar(select(Agent).where(Agent.id == agent_id, Agent.owner_id == owner))
        if agent is None:
            raise HTTPException(404, 'Agent not found')
        return agent

    @app.middleware('http')
    async def security_headers(request, call_next):
        response = await call_next(request)
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Cache-Control'] = 'no-store'
        return response

    @app.get('/health/live')
    def live():
        return {'status': 'ok'}

    @app.get('/health/ready')
    def ready(db: Session = Depends(session)):
        try:
            db.execute(text('SELECT id FROM marketplace_agents LIMIT 1'))
        except Exception:
            raise HTTPException(503, 'Database or migrations unavailable')
        return {'status': 'ready'}

    @app.get('/api/v1/agents', response_model=list[PublicAgent])
    def catalog(q: str = Query(default='', max_length=100),
                limit: int = Query(default=20, ge=1, le=100),
                offset: int = Query(default=0, ge=0), db: Session = Depends(session)):
        statement = select(Agent).where(Agent.published.is_(True))
        if q:
            statement = statement.where(Agent.name.icontains(q, autoescape=True))
        return db.scalars(statement.order_by(Agent.id).offset(offset).limit(limit)).all()

    @app.get('/api/v1/me/agents', response_model=list[PrivateAgent])
    def mine(owner=Depends(identity), db: Session = Depends(session)):
        return db.scalars(select(Agent).where(Agent.owner_id == owner).order_by(Agent.id)).all()

    @app.post('/api/v1/me/agents', response_model=PrivateAgent, status_code=201)
    def create(payload: AgentInput, owner=Depends(identity), db: Session = Depends(session)):
        agent = Agent(id=str(uuid.uuid4()), owner_id=owner, **payload.model_dump(), published=False)
        db.add(agent)
        db.commit()
        db.refresh(agent)
        return agent

    @app.put('/api/v1/me/agents/{agent_id}', response_model=PrivateAgent)
    def edit(agent_id: str, payload: AgentInput, owner=Depends(identity), db: Session = Depends(session)):
        agent = owned(agent_id, owner, db)
        for key, value in payload.model_dump().items():
            setattr(agent, key, value)
        db.commit()
        db.refresh(agent)
        return agent

    @app.patch('/api/v1/me/agents/{agent_id}/publication', response_model=PrivateAgent)
    def publish(agent_id: str, payload: Publication, owner=Depends(identity), db: Session = Depends(session)):
        agent = owned(agent_id, owner, db)
        agent.published = payload.published
        db.commit()
        db.refresh(agent)
        return agent

    return app
