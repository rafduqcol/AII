"""
URL configuration for FURBO project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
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
from app.views import inicio, carga, ultima_temporada, list_equipos, detalles_equipo, estadios_mas_aforo

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', inicio),
    path('cargar/', carga),
    path('ultimaTemporada/', ultima_temporada),
    path('equipos/', list_equipos),
    path('equipos/<int:equipo_id>/', detalles_equipo, name='detalles_equipo'),
    path('estadiosMayores/', estadios_mas_aforo),

]
