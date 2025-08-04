"""
URL configuration for VINOS project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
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
from app.views import inicio, cargar, vinos_por_denominacion, buscar_vinos_por_anyo, buscar_vinos_por_uva

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', inicio),
    path('cargar/', cargar),
    path('vinosPorDenominacion/', vinos_por_denominacion),
    path('vinosPorAnyo/', buscar_vinos_por_anyo, name='vinos_por_anyo'),
    path('buscarPorUvas/', buscar_vinos_por_uva, name='vinos_por_uva'),
]
