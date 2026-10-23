import uuid


class NotificationNotFoundError(Exception):
    def __init__(self, notification_id: uuid.UUID) -> None:
        self.notification_id = notification_id
        super().__init__(f"Notification {notification_id} not found")


class NotificationUnchangedError(Exception):
    def __init__(self, notification_id: uuid.UUID) -> None:
        self.notification_id = notification_id
        super().__init__(f"Notification {notification_id} has no changes")


class NotificationHasDeliveryInProgressError(Exception):
    def __init__(self, notification_id: uuid.UUID) -> None:
        self.notification_id = notification_id
        super().__init__(f"Notification {notification_id} has a delivery in progress")


class NotificationNotResendableError(Exception):
    def __init__(self, notification_id: uuid.UUID) -> None:
        self.notification_id = notification_id
        super().__init__(
            f"Notification {notification_id} can only be resent after a failed delivery"
        )
