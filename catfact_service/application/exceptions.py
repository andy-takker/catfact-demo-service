class CatFactUnavailable(Exception):
    """Raised when the upstream cat-fact provider is unreachable
    and no cached fallback is available."""
