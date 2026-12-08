class PDFPlatformError(Exception):
    """Base application error."""


class InvalidPDFError(PDFPlatformError):
    pass


class EncryptedPDFError(PDFPlatformError):
    pass


class InvalidPageRangeError(PDFPlatformError):
    pass
