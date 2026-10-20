from enum import StrEnum


class DeliveryStatus(StrEnum):
    IN_PROGRESS = ("in_progress",)
    SUCCEEDED = ("succeeded",)
    FAILED = "failed"
