import pytest

from app.channels.channel_strategy import ChannelMessage
from app.channels.email_channel import EmailChannel
from app.channels.exceptions import ChannelValidationError


def make_message(recipient: str) -> ChannelMessage:
    return ChannelMessage(title="A title", content="a content", recipient=recipient)


@pytest.mark.parametrize(
    "recipient", ["user@example.com", "user@mail.example.com", "first.last+tag@example.org"]
)
def test_validate_accepts_valid_recipient(recipient: str) -> None:
    # Arrange
    channel = EmailChannel()
    channel_message = make_message(recipient=recipient)

    # Act
    channel.validate(channel_message)

    # Assert: no exception raised


@pytest.mark.parametrize("recipient", ["no-at-sign", "@example.com", "user@", "a@b"])
def test_validate_rejects_invalid_recipient(recipient: str) -> None:
    # Arrange
    channel = EmailChannel()
    channel_message = make_message(recipient=recipient)

    # Act Assert
    with pytest.raises(ChannelValidationError) as exc_info:
        channel.validate(channel_message)
    assert str(exc_info.value)
