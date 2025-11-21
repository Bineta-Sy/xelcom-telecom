from django.utils import translation

class UserLanguageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.user.is_authenticated and request.user.langue:
            translation.activate(request.user.langue)
            request.session[translation.LANGUAGE_SESSION_KEY] = request.user.langue
        return self.get_response(request)
