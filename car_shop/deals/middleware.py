from django.shortcuts import redirect


class AdminAccessMiddleware:
    """Middleware для защиты админ-панели от обычных пользователей"""
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        if request.path.startswith('/deals/admin-panel/'):
            # Пропускаем страницы без проверки
            allowed_paths = [
                '/deals/admin-panel/login/',
                '/deals/admin-panel/logout/',
                '/deals/admin-panel/access-denied/',
            ]
            
            if request.path in allowed_paths:
                return self.get_response(request)
            
            # Если не авторизован — на страницу входа
            if not request.user.is_authenticated:
                return redirect('admin_login')
            
            # Если авторизован, но не админ — страница ошибки
            if not (request.user.is_superuser or request.user.is_staff):
                return redirect('admin_access_denied')
        
        return self.get_response(request)