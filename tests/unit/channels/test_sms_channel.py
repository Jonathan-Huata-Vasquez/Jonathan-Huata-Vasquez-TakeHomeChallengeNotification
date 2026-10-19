import pytest

from app.channels.channel_strategy import ChannelMessage
from app.channels.exceptions import ChannelValidationError
from app.channels.sms_channel import SmsChannel


def make_message(recipient: str, content: str = "a content") -> ChannelMessage:
    return ChannelMessage(title="A title", content=content, recipient=recipient)


@pytest.mark.parametrize("recipient", ["+5491112345678", "+549111234567", "+54911123456"])
def test_validate_accepts_valid_recipient(recipient: str) -> None:
    # Arrange
    channel = SmsChannel()
    channel_message = make_message(recipient=recipient)

    # Act
    channel.validate(channel_message)

    # Assert: no exception raised


@pytest.mark.parametrize(
    "recipient", ["1112345678", "+54 9 11 1234 5678", "+0123456789", "+1234567"]
)
def test_validate_rejects_invalid_recipient(recipient: str) -> None:
    # Arrange
    channel = SmsChannel()
    channel_message = make_message(recipient=recipient)

    # Act Assert
    with pytest.raises(ChannelValidationError) as exc_info:
        channel.validate(channel_message)
    assert str(exc_info.value)


@pytest.mark.parametrize("content", ["a" * 160])
def test_validate_accepts_valid_content(content: str) -> None:
    # Arrange
    channel = SmsChannel()
    channel_message = make_message(recipient="+5491112345678", content=content)

    # Act
    channel.validate(channel_message)

    # Assert: no exception raised


@pytest.mark.parametrize("content", ["a" * 161])
def test_validate_rejects_invalid_content(content: str) -> None:
    # Arrange
    channel = SmsChannel()
    channel_message = make_message(recipient="+5491112345678", content=content)

    # Act Assert
    with pytest.raises(ChannelValidationError) as exc_info:
        channel.validate(channel_message)
    assert str(exc_info.value)
