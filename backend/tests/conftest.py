import sys
import os
from pathlib import Path

backend_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(backend_dir))

from app.database import init_db
from app.config import settings

# Point test db to memory or a test file
settings.database_url = str(backend_dir / "test_triagedesk.db")
init_db()
