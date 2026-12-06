"""Errors Part 1 raises on purpose. Each carries a message the UI can show the user as is."""


class FormProcessingError(Exception):
    """Base for every expected failure while processing a form."""


class UnreadableFileError(FormProcessingError):
    """The upload is not a readable PDF or image."""


class OcrFailedError(FormProcessingError):
    """Azure Document Intelligence could not read the form."""


class ExtractionFailedError(FormProcessingError):
    """Azure OpenAI could not be reached or returned an error."""


class ExtractionRefusedError(FormProcessingError):
    """The model declined to extract the form."""
