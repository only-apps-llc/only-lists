"""Data models for the lists feature."""
from typing import List, Optional, TypedDict
from datetime import datetime
import uuid


class ListItem(TypedDict):
    """Single item within a list."""
    id: str
    text: str
    checked: bool
    created_at: datetime
    order: int


class UserList(TypedDict):
    """A user-created list containing items."""
    id: str
    name: str
    items: List[ListItem]
    created_at: datetime
    updated_at: datetime
    color: Optional[str]  # For future UI enhancement


def create_list_item(text: str, order: int = 0) -> ListItem:
    """Create a new list item."""
    return ListItem(
        id=str(uuid.uuid4()),
        text=text,
        checked=False,
        created_at=datetime.now(),
        order=order
    )


def create_user_list(name: str, color: Optional[str] = None) -> UserList:
    """Create a new user list."""
    return UserList(
        id=str(uuid.uuid4()),
        name=name,
        items=[],
        created_at=datetime.now(),
        updated_at=datetime.now(),
        color=color
    )
