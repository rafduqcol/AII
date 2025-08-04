from django.shortcuts import render

from app.forms import VinosPorAnyo, VinosPorUvas
from app.models import Uva, Vino
from app.populateDB import populate
# Create your views here.

def inicio(request):
    vinos = Vino.objects.all()
    length = len(vinos)
    return render(request, 'inicio.html', {'length': length})

def cargar(request):
    populate()
    vinos = Vino.objects.all()
    length = len(vinos)

    return render(request, 'carga.html', {'inf': 'Se han cargado ' + str(length) + ' vinos en la base de datos'})

def vinos_por_denominacion(request):
    vinos = Vino.objects.all()
    return render(request, 'vinos_por_denominacion.html', {'vinos': vinos})

def vinos_por_anyo(request):
    year = request.GET.get('year')  # Obtiene el año del formulario
    vinos = []
    
    if year:
        vinos = Vino.objects.filter(nombre__icontains=year)
    
    return render(request, 'vinos_por_anyo.html', {'vinos': vinos, 'year': year})


def buscar_vinos_por_anyo(request):
    formulario = VinosPorAnyo()
    vinos = None
    anyo =""
    
    if request.method=='POST':
        formulario = VinosPorAnyo(request.POST)
        
        if formulario.is_valid():
            anyo = formulario.cleaned_data['anyo']
            vinos = Vino.objects.filter(nombre__contains=anyo)
            
    return render(request, 'vinos_por_anyo.html', {'formulario':formulario, 'vinos':vinos, 'anyo':anyo})

def buscar_vinos_por_uva(request):
    formulario = VinosPorUvas()
    vinos = None
    
    if request.method=='POST':
        formulario = VinosPorUvas(request.POST)      
        if formulario.is_valid():
            uva = Uva.objects.get(idUva=formulario.cleaned_data['uva'].idUva)
            vinos = uva.vino_set.all()
            
    return render(request, 'vinos_por_uva.html', {'formulario':formulario, 'vinos':vinos})

def index(request):
    return render(request, 'index.html')



