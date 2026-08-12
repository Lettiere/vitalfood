from .services import accessible_customers


class CurrentTenantMiddleware:
    SESSION_KEY = "current_customer_public_id"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.current_customer = None
        if request.user.is_authenticated:
            allowed = accessible_customers(request.user)
            selected = request.session.get(self.SESSION_KEY)
            if selected:
                request.current_customer = allowed.filter(public_id=selected).first()
            if request.current_customer is None and allowed.count() == 1:
                request.current_customer = allowed.first()
        return self.get_response(request)

