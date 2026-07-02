from django.conf import settings


class InstanceHeaderMiddleware:
    """
    Adds an `X-Served-By` header to every response, indicating which
    Django backend container (backend1 / backend2) handled the request.

    This makes it easy to verify from Postman/curl that Nginx is really
    load balancing across both instances.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response["X-Served-By"] = getattr(settings, "INSTANCE_NAME", "backend")
        return response
