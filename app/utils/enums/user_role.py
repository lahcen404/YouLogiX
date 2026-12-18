
from enum import Enum


class UserRole(str, Enum):
    MANAGER = "manager"
    DRIVER = "driver"
    SENDER = "sender"
    RECIPIENT = "recipient"
