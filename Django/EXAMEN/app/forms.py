#encoding:utf-8
from django import forms

from app.models import Genero, Pelicula
   
class SpinBoxGeneros(forms.Form):
    genero = forms.ModelChoiceField(label="Seleccione un genero", queryset=Genero.objects.all())    
    
class PeliculaBusquedaForm(forms.Form):
    idPelicula = forms.CharField(label="Id de Pelicula", widget=forms.TextInput, required=True)