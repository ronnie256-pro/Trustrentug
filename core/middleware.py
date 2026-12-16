class ContentSecurityPolicyMiddleware:
    """
    Custom Middleware to enforce hardened Content Security Policy headers,
    permitting Cloudflare Insights, Google ReCAPTCHA, FontAwesome CDN, Leaflet, and static assets.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        if response is not None and hasattr(response, '__setitem__'):
            csp_script_src = (
                "'self' 'unsafe-inline' "
                "https://www.google.com/recaptcha/ "
                "https://www.gstatic.com/recaptcha/ "
                "https://cdnjs.cloudflare.com "
                "https://unpkg.com "
                "https://static.cloudflareinsights.com "
                "https://cloudflareinsights.com"
            )

            csp_policy = (
                "default-src 'self'; "
                f"script-src {csp_script_src}; "
                f"script-src-elem {csp_script_src}; "
                "style-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com https://fonts.googleapis.com https://unpkg.com; "
                "font-src 'self' data: https://cdnjs.cloudflare.com https://fonts.gstatic.com; "
                "img-src 'self' data: blob: https:; "
                "frame-src 'self' https://www.google.com/recaptcha/ https://recaptcha.google.com/ https://pay.pesapal.com https://cybqa.pesapal.com; "
                "connect-src 'self' https://static.cloudflareinsights.com https://cloudflareinsights.com https://www.google.com/recaptcha/ https://nominatim.openstreetmap.org https:; "
                "object-src 'none'; "
                "base-uri 'self'; "
                "frame-ancestors 'none'; "
                "form-action 'self' https://pay.pesapal.com https://cybqa.pesapal.com;"
            )

            response['Content-Security-Policy'] = csp_policy
        return response
