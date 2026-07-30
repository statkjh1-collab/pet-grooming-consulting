import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import NullPool

load_dotenv()


def _normalize(url: str) -> str:
    # sqlalchemy는 postgres:// 접두사를 인식하지 못하므로 보정
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql://", 1)
    return url


DATABASE_URL = os.getenv("DATABASE_URL")
# 스키마 생성/DDL 전용 연결. Supabase pooler(transaction 모드, 6543)는 DDL에 적합하지 않으므로
# session 모드(5432)나 direct connection을 따로 지정한다. 없으면 DATABASE_URL을 그대로 재사용한다.
SUPABASE_DIRECT_URL = os.getenv("SUPABASE_DIRECT_URL") or DATABASE_URL

if DATABASE_URL:
    # Supabase/Render 등 pooler 기반 Postgres.
    # PgBouncer transaction 모드는 자체적으로 커넥션을 풀링하므로, SQLAlchemy 쪽 클라이언트
    # 풀(QueuePool)과 이중으로 겹치지 않도록 NullPool을 쓴다. psycopg2는 서버사이드 prepared
    # statement를 자동 사용하지 않아 asyncpg처럼 statement_cache_size를 따로 끌 필요는 없다.
    engine = create_engine(
        _normalize(DATABASE_URL),
        poolclass=NullPool,
        connect_args={"sslmode": "require"},
    )
    schema_engine = (
        engine
        if SUPABASE_DIRECT_URL == DATABASE_URL
        else create_engine(
            _normalize(SUPABASE_DIRECT_URL),
            poolclass=NullPool,
            connect_args={"sslmode": "require"},
        )
    )
else:
    # 로컬 개발 기본값 — Postgres 미설정 시 SQLite로 폴백
    DB_PATH = Path(__file__).parent / "startup.db"
    engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
    schema_engine = engine

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
