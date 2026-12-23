"""Errors raised while communicating with Ohana-Vision."""


class VisionClientError(RuntimeError):
    """Raised when data cannot be sent to Ohana-Vision."""


class VisionRejectedError(VisionClientError):
    """Raised when Vision refuses this very payload: resending cannot succeed."""
