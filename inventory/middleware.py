from django.utils.deprecation import MiddlewareMixin
import time
from loguru import logger

class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        response = self.get_response(request)
        
        response['X-Content-Type-Options'] = 'nosniff'
        
        return response

class RequestLoggingMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        
        logger.add("logs/requests.log")
    
    def __call__(self, request):
        start_time = time.time()
        ip_address = self.get_client_ip(request)
        
        response = self.get_response(request)
        
        duration = time.time() - start_time
        
        logger.info(
            f"Request: {request.method} {request.path} | "
            f"IP: {ip_address} | "
            f"Status: {response.status_code} | "
            f"Duration: {duration:.3f}s | "
            f"User-Agent: {request.META.get('HTTP_USER_AGENT', 'Unknown')}"
        )
        
        return response
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip