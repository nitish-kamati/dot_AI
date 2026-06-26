"""
Database Connection Manager
Responsibility: Connects to the SQLite database and provides SQLAlchemy session generation.
Enforces SQLite WAL (Write-Ahead Logging) mode and foreign keys on each new connection.
"""
import os
import logging
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, scoped_session
from src.models.base import Base

logger = logging.getLogger(__name__)

# Default local database URL
DB_URL = "sqlite:///storage/database.db"

class DatabaseManager:
    """Singleton connection pool and session creator for SQLite."""
    _instance = None
    
    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
        
    def __init__(self, db_url: str = DB_URL):
        if self._initialized:
            return
            
        # Ensure target storage directories exist
        db_path = db_url.replace("sqlite:///", "")
        if db_path and not db_path.startswith(":memory:"):
            db_dir = os.path.dirname(os.path.abspath(db_path))
            os.makedirs(db_dir, exist_ok=True)
            
        logger.info(f"Initializing database engine with URL: {db_url}")
        self.engine = create_engine(
            db_url,
            connect_args={"check_same_thread": False}  # Safe for QThreads
        )
        
        # Enforce foreign key constraints and WAL mode in SQLite connections
        @event.listens_for(self.engine, "connect")
        def set_sqlite_pragma(dbapi_connection, connection_record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON;")
            cursor.execute("PRAGMA journal_mode=WAL;")
            cursor.close()
            
        self.session_factory = sessionmaker(
            bind=self.engine,
            autocommit=False,
            autoflush=False
        )
        self.scoped_session = scoped_session(self.session_factory)
        self._initialized = True
        
    def get_session(self):
        """Returns a thread-safe scoped session."""
        return self.scoped_session()
        
    def init_db(self):
        """Initializes database schema mapping by creating all tables."""
        logger.info("Initializing database tables...")
        Base.metadata.create_all(bind=self.engine)
        
        # Phase 4 Automatic Schema Migration checks
        from sqlalchemy import inspect, text
        try:
            inspector = inspect(self.engine)
            if "settings" in inspector.get_table_names():
                columns = [c["name"] for c in inspector.get_columns("settings")]
                with self.engine.begin() as conn:
                    if "default_difficulty" not in columns:
                        conn.execute(text("ALTER TABLE settings ADD COLUMN default_difficulty VARCHAR(20) DEFAULT 'MEDIUM'"))
                        logger.info("Migration: Added default_difficulty column to settings table.")
                    if "default_interview_mode" not in columns:
                        conn.execute(text("ALTER TABLE settings ADD COLUMN default_interview_mode VARCHAR(50) DEFAULT 'TECHNICAL'"))
                        logger.info("Migration: Added default_interview_mode column to settings table.")
                    if "default_question_count" not in columns:
                        conn.execute(text("ALTER TABLE settings ADD COLUMN default_question_count INTEGER DEFAULT 5"))
                        logger.info("Migration: Added default_question_count column to settings table.")
        except Exception as e:
            logger.error(f"Failed to run Phase 4 auto-migration schema checks: {e}")
            
        logger.info("Database tables successfully created and verified.")
        
    def close_all(self):
        """Cleans up active scoped session connections."""
        self.scoped_session.remove()
