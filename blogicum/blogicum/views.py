from django.shortcuts import render
from django.contrib.auth import get_user_model

User = get_user_model()

def csrf_failure(request, reason="", exception=None):
    context = {'reason': reason}
    return render(request, 'pages/403csrf.html', context, status=403)

def page_not_found(request, exception):
    return render(request, 'pages/404.html', status=404)

def server_error(request):
    return render(request, 'pages/500.html', status=500)
