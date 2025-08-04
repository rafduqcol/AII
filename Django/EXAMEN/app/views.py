import shelve
from django.shortcuts import get_object_or_404, render
from django.conf import settings
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import authenticate, login, logout
from django.http import HttpResponseRedirect
from django.db.models import Count, Q
from app.populateDB import populate
from app.models import Genero
from app.forms import PeliculaBusquedaForm, SpinBoxGeneros
from app.models import Puntuacion, Pelicula, Usuario
from app.recommendations import calculateSimilarItems, getRecommendations, transformPrefs

# Create your views here.

#Apartado A
def index(request):
    #Falta poner el length
    return render(request, 'index.html', {'index': 'index', 'STATIC_URL': settings.STATIC_URL})


# Aparatado B
def loadDict():
    Prefs={}   # matriz de usuarios y puntuaciones a cada a items
    shelf = shelve.open("dataRS.dat")
    ratings = Puntuacion.objects.all()
    for ra in ratings:
        user = int(ra.idUsuario.idUsuario)
        itemid = int(ra.idPelicula.idPelicula)
        rating = float(ra.puntuacion)
        Prefs.setdefault(user, {})
        Prefs[user][itemid] = rating
    shelf['Prefs']=Prefs
    shelf['ItemsPrefs']=transformPrefs(Prefs)
    shelf['SimItems']=calculateSimilarItems(Prefs, n=10)
    shelf.close()


def CargarRECSYS(request):
    loadDict()
    return HttpResponseRedirect('/index.html')

def populateDatabase(request):
    populate()
    return HttpResponseRedirect('/index.html')


#Apartado C
def peliculas_por_genero(request):
    formulario = SpinBoxGeneros()
    peliculas = None
    
    if request.method=='POST':
        formulario = PeliculaBusquedaForm(request.POST)      
        if formulario.is_valid():
            genero = Genero.objects.get(nombre=formulario.cleaned_data['genero'])
            peliculas = genero.pelicula_set.all()
            
    return render(request, 'peliculas_por_generos.html', {'formulario':formulario, 'peliculas':peliculas})

def index(request):
    return render(request, 'index.html')


# Apartado D
def peliculas_mas_puntuadas(request):
   return None


# Apartado E dada una pelicula, mostrar los mejores usuarios a los que podria gustarle
def recomendar_usuarios_pelicula(request):
    formulario = PeliculaBusquedaForm()
    items = None
    pelicula = None
    
    if request.method=='POST':
        form = PeliculaBusquedaForm(request.POST)
        if form.is_valid():
            idPelicula = form.cleaned_data['idPelicula']
            pelicula = get_object_or_404(Pelicula, pk=idPelicula)
            shelf = shelve.open("dataRS.dat")
            Prefs = shelf['ItemsPrefs']
            shelf.close()
            rankings = getRecommendations(Prefs,int(idPelicula))
            recomendadas = rankings[:3]
            usuarios = []
            puntuaciones = []
            for re in recomendadas:
                usuarios.append(Usuario.objects.get(pk=re[1]))
                puntuaciones.append(re[0])
            items= zip(usuarios,puntuaciones)
            
    return render(request, 'recomendar_usuarios_peliculas.html', {'formulario':formulario, 'items':items, 'pelicula':pelicula, 'STATIC_URL':settings.STATIC_URL})


# @login_required(login_url='/ingresar')
# def populateDatabase(request):
#     populate()
#     logout(request)  # se hace logout para obligar a login cada vez que se vaya a poblar la BD
 
#     return HttpResponseRedirect('/index.html')


# def loadRS(request):
#     loadDict()
#     return HttpResponseRedirect('/index.html')


# def index(request):
#     peliculas = Pelicula.objects.all()
#     length = len(peliculas)
#     return render(request, 'index.html',{'STATIC_URL':settings.STATIC_URL, 'length':length})




def ingresar(request):
    formulario = AuthenticationForm()
    if request.method=='POST':
        formulario = AuthenticationForm(request.POST)
        usuario=request.POST['username']
        clave=request.POST['password']
        acceso=authenticate(username=usuario,password=clave)
        if acceso is not None:
            if acceso.is_active:
                login(request, acceso)
                return (HttpResponseRedirect('/populate'))
            else:
                return render(request, 'mensaje_error.html',{'error':"USUARIO NO ACTIVO",'STATIC_URL':settings.STATIC_URL})
        else:
            return render(request, 'mensaje_error.html',{'error':"USUARIO O CONTRASEÑA INCORRECTOS",'STATIC_URL':settings.STATIC_URL})
                     
    return render(request, 'ingresar.html', {'formulario':formulario, 'STATIC_URL':settings.STATIC_URL})

