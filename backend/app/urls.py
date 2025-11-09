"""
URL configuration for app project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path
from ninja import NinjaAPI
from api import documents, agent, auth, leads, campaigns, webhook
from api.middleware import JWTAuth

# Initialize Django Ninja API
api = NinjaAPI(
    title="Lead Nurturing Agent API",
    description="API for Lead Nurturing Workflow AI Agent",
    version="1.0.0"
)

# Public endpoints (no auth required)
api.add_router("/auth", auth.router)

# Protected endpoints (JWT auth required)
api.add_router("/documents", documents.router, auth=JWTAuth())
api.add_router("/agent", agent.router, auth=JWTAuth())
api.add_router("/leads", leads.router, auth=JWTAuth())
api.add_router("/campaigns", campaigns.router, auth=JWTAuth())
api.add_router("/webhook", webhook.router)  # Webhook doesn't require auth (uses email verification)

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", api.urls),
]
