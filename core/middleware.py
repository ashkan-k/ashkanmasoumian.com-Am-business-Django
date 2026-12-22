class ThemeMiddleware:
    """Middleware to handle theme from cookies"""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        requested = (request.GET.get("lang") or "").split("-")[0].lower()
        if requested in ("en", "fa", "ar"):
            request.COOKIES["django_language"] = requested
        response = self.get_response(request)
        if requested in ("en", "fa", "ar"):
            from django.conf import settings
            response.set_cookie(
                settings.LANGUAGE_COOKIE_NAME,
                requested,
                max_age=settings.LANGUAGE_COOKIE_AGE,
                path=settings.LANGUAGE_COOKIE_PATH or "/",
                samesite=settings.LANGUAGE_COOKIE_SAMESITE,
            )
        return response
