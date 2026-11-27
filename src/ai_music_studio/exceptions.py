class StudioError(Exception):
    """Base application error."""


class ConfigurationError(StudioError):
    pass


class APIConnectionError(StudioError):
    pass


class GenerationError(StudioError):
    pass


class AmbiguousGenerationError(GenerationError):
    """Submission may have reached the server; automatic retry is unsafe."""


class DownloadError(StudioError):
    pass


class AudioValidationError(StudioError):
    pass


class VideoGenerationError(StudioError):
    pass

