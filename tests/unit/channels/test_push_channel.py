import pytest

from app.channels.channel_strategy import ChannelMessage
from app.channels.exceptions import ChannelValidationError
from app.channels.push_channel import PushChannel


def make_message(recipient: str, content: str = "a content") -> ChannelMessage:
    return ChannelMessage(title="A title", content=content, recipient=recipient)


@pytest.mark.parametrize("recipient", ["a" * 32, "a" * 255, "fcm_TOKEN-123:abcDEF" * 2])
def test_validate_accepts_valid_recipient(recipient: str) -> None:
    # Arrange
    channel = PushChannel()
    channel_message = make_message(recipient=recipient)

    # Act
    channel.validate(channel_message)

    # Assert: no exception raised


@pytest.mark.parametrize(
    "recipient", ["a" * 31, "a" * 256, "fcm _TOKEN-123:abcDEF" * 2, "fcm#_TOKEN-123:abcDEF" * 2]
)
def test_validate_rejects_invalid_recipient(recipient: str) -> None:
    # Arrange
    channel = PushChannel()
    channel_message = make_message(recipient=recipient)

    # Act Assert
    with pytest.raises(ChannelValidationError) as exc_info:
        channel.validate(channel_message)
    assert str(exc_info.value)
