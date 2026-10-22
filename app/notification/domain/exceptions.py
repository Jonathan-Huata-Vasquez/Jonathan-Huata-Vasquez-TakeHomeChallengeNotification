import uuid


class NotificationNotFoundError(Exception):
    def __init__(self, notification_id: uuid.UUID) -> None:
        self.notification_id = notification_id
        super().__init__(f"Notification {notification_id} not found")
