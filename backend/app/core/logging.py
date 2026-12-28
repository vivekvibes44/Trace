import json
import logging
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path

logger = logging.getLogger("uvicorn.error")


@contextmanager
def open_error_log(path: Path) -> Iterator[logging.Logger]:
    path.parent.mkdir(parents=True, exist_ok=True)
    handler = RotatingFileHandler(path, maxBytes=1_048_576, backupCount=3, encoding="utf-8")
    file_logger = logging.Logger("trace.errors")
    file_logger.addHandler(handler)
    try:
        yield file_logger
    finally:
        handler.close()


def log_request(
    request_id: str, status_code: int, error: str | None = None,
    *, error_log: logging.Logger | None, route: str | None,
) -> None:
    entry = {"event": "http.request", "request_id": request_id, "status_code": status_code}
    if status_code < 500:
        logger.info("%s", json.dumps(entry))
        return

    if error is not None:
        entry["error_type"] = error
    entry["route"] = route
    entry["timestamp"] = datetime.now(UTC).isoformat()
    message = json.dumps(entry)
    logger.error("%s", message)
    if error_log is not None:
        error_log.error("%s", message)
