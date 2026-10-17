class ChannelError(Exception):
    pass


class ChannelDeliveryError(ChannelError):
    pass


class ChannelValidationError(ChannelError):
    pass


class ChannelNotRegisteredError(ChannelError):
    pass
