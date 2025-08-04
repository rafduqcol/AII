from django.shortcuts import get_object_or_404, render

from app.populateDB import populateDB
from app.models import Temporada, Partido, Equipo

# Create your views here.

def inicio(request):
    temporadas = Temporada.objects.all()
    length = len(temporadas)
    return render(request, 'inicio.html', {'temporadas': temporadas, 'length': length})

def carga(request):
    populateDB()
    temporadas = Temporada.objects.all()
    length = len(temporadas)
    return render(request, 'carga.html', {'info': 'Hay almacenadas ' + str(length) + ' temporadas en la base de datos.'})

#Devuelve los partido de la ultima temporada
def ultima_temporada(request):
    #Ultima temporada
    ultima_temporada = Temporada.objects.all().last()
    partidos = Partido.objects.filter(jornada__temporada=ultima_temporada)
    
    return render(request, 'ultima_temporada.html', {'partidos': partidos, 
                                                     'anyo': ultima_temporada.anyo,
                                                     'siguiente': ultima_temporada.anyo+1})

def list_equipos(request):
    equipos = Equipo.objects.all()
    return render(request, 'list_equipos.html', {'equipos': equipos})

def detalles_equipo(request, equipo_id):
    equipo = get_object_or_404(Equipo, pk=equipo_id)
    print(equipo)
    return render(request, 'equipo.html', {'equipo': equipo})

# Calcula los 5 estadios con mayor aforo
def estadios_mas_aforo(request):
    equipos = Equipo.objects.order_by('-aforo')[:5]
    return render(request, 'estadios_mas_aforo.html', {'equipos': equipos})