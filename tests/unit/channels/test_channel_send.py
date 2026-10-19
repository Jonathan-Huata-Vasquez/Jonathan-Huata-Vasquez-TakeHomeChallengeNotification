import pytest

from app.channels import simulation
from app.channels.channel_strategy import ChannelMessage, ChannelStrategy
from app.channels.email_channel import EmailChannel
from app.channels.exceptions import ChannelDeliveryError
from app.channels.push_channel import PushChannel
from app.channels.simulation import FAIL_MARKER
from app.channels.sms_channel import SmsChannel


@pytest.fixture(autouse=True)
def no_simulated_delay(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(simulation, "SIMULATED_DELAY_SECONDS", 0)


def make_message(content: str) -> ChannelMessage:
    return ChannelMessage(title="A title", content=content, recipient="a recipient")


ALL_CHANNELS = [
    pytest.param(EmailChannel(), id="email"),
    pytest.param(SmsChannel(), id="sms"),
    pytest.param(PushChannel(), id="push"),
]


@pytest.mark.parametrize("strategy", ALL_CHANNELS)
async def test_send_with_fail_marker_on_first_attempt_raises_delivery_error(
    strategy: ChannelStrategy,
) -> None:
    # Arrange
    channel_message = make_message(content="this will " + FAIL_MARKER + " fail")

    # Act Assert
    with pytest.raises(ChannelDeliveryError) as exc_info:
        await strategy.send(message=channel_message, attempt=1)
    assert str(exc_info.value)


@pytest.mark.parametrize("strategy", ALL_CHANNELS)
@pytest.mark.parametrize("attemp", [2, 3])
async def test_send_with_fail_marker_on_retry_succeeds(
    strategy: ChannelStrategy, attemp: int
) -> None:
    # Arrange
    channel_message = make_message(content="this will" + FAIL_MARKER + " fail")

    # Act
    await strategy.send(message=channel_message, attempt=attemp)

    # Assert no exception raised


@pytest.mark.parametrize("strategy", ALL_CHANNELS)
async def test_send_without_fail_marker_succeeds(strategy: ChannelStrategy) -> None:
    # Arrange
    channel_message = make_message(content="this will not fail")

    # Act
    await strategy.send(message=channel_message, attempt=1)

    # Assert no exception raised
