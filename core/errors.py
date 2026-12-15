"""Exceptions used by the audio steganography modules."""


class SteganographyError(Exception):
    """Base class for expected application errors."""


class InvalidAudioError(SteganographyError):
    """The input cannot be read as a WAV PCM 16-bit file."""


class EmptyMessageError(SteganographyError):
    """The message to encode is empty."""


class CapacityError(SteganographyError):
    """The audio does not have enough LSB capacity for the message."""


class NoMessageError(SteganographyError):
    """The audio does not contain this application's magic header."""


class CorruptDataError(SteganographyError):
    """The embedded message metadata or payload is invalid."""


class IncompatibleSignalError(SteganographyError):
    """Audio signals cannot be compared because their shapes differ."""
