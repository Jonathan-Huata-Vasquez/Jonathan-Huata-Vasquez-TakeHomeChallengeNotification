from enum import StrEnum


class Channel(StrEnum):
    EMAIL = ("email",)
    SMS = ("sms",)
    PUSH = "push"
