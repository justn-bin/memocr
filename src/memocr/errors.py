class MemocrError(Exception):
    """Base exception for memocr."""


class UnsupportedInputError(MemocrError):
    """Raised when the input file type is unsupported."""


class BackendUnavailableError(MemocrError):
    """Raised when an optional backend is requested but unavailable."""
