
class AppException(Exception):
    """
    Base exception for application-specific errors.
    """

    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code

        super().__init__(message)

class NotFoundException(AppException):
    """
    Raised when a requested resource does not exist.
    """

    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, status_code=404)


class ConflictException(AppException):
    """
    Raised when a resource conflicts with existing data.
    """

    def __init__(self, message: str = "Resource already exists"):
        super().__init__(message, status_code=409)


class BadRequestException(AppException):
    """
    Raised when a business operation cannot be performed.
    """

    def __init__(self, message: str = "Bad request"):
        super().__init__(message, status_code=400)


class UnauthorizedException(AppException):
    """
    Raised when authentication fails.
    """

    def __init__(self, message: str = "Invalid email or password"):
        super().__init__(message, status_code=401)


class ForbiddenException(AppException):
    """Raised when an authenticated user cannot access a resource."""

    def __init__(self, message: str = "You do not have permission to access this resource"):
        super().__init__(message, status_code=403)