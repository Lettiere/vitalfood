from functools import wraps

from django.shortcuts import redirect


def protected_web_view(view_func):
    """Protege páginas HTML internas; anônimos retornam à Home pública."""
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("website:home")
        return view_func(request, *args, **kwargs)
    return wrapped

