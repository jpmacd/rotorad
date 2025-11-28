import logging
from django.db import connections, DatabaseError

logger = logging.getLogger("rotorad")


def healthcheck_db(alias: str) -> bool:
    try:
        connections[alias].ensure_connection()
        return True
    except DatabaseError:
        return False
    finally:
        connections[alias].close()
