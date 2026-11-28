from copy import deepcopy
from datetime import datetime, timezone
from uuid import uuid4

from app.db import get_database
from app.models.commission import (
    CommissionRequest,
    CommissionRequestCreate,
    CommissionStatus,
)

# Editable board settings until an admin UI exists.
_BOARD_STATUS = CommissionStatus(
    isOpen=True,
    slotsTotal=5,
    slotsTaken=2,
    note="Open for a few cozy OC pieces. Personal use by default — mention merch/commercial needs in the form.",
)

_memory_requests: list[dict] = []


async def get_status() -> CommissionStatus:
    """Returns the current commissions open/closed slot board."""
    db = get_database()
    if db is None:
        return _BOARD_STATUS

    doc = await db["commission_status"].find_one({"_id": "board"})
    if doc is None:
        payload = _BOARD_STATUS.model_dump()
        await db["commission_status"].insert_one({"_id": "board", **payload})
        return _BOARD_STATUS

    cleaned = {key: value for key, value in doc.items() if key != "_id"}
    return CommissionStatus.model_validate(cleaned)


async def create_request(payload: CommissionRequestCreate) -> CommissionRequest:
    """Stores a new commission request in memory or Mongo and returns it."""
    status = await get_status()
    slots_left = max(0, status.slotsTotal - status.slotsTaken)
    if not status.isOpen or slots_left <= 0:
        raise ValueError("Commissions are currently closed.")

    record = CommissionRequest(
        id=str(uuid4()),
        createdAt=datetime.now(timezone.utc),
        status="new",
        **payload.model_dump(),
    )
    doc = record.model_dump()

    db = get_database()
    if db is None:
        _memory_requests.append(deepcopy(doc))
    else:
        await db["commission_requests"].insert_one(deepcopy(doc))

    return record
