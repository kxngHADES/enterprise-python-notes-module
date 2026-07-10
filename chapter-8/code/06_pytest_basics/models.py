"""
Application models (hypothetical BugZot app).
BEFORE: Models with no tests.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class User:
    username: str
    email: str
    password: str
    id: Optional[int] = None
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class Bug:
    title: str
    description: str
    severity: str  # 'low', 'medium', 'high', 'critical'
    reporter: str  # username of reporter
    id: Optional[int] = None
    status: str = 'open'
    created_at: datetime = field(default_factory=datetime.utcnow)
