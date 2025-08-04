#encoding:utf-8
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

class Usuario(models.Model):
    idUsuario = models.TextField(primary_key=True)
    def __str__(self):
        return self.idUsuario
    
    class Meta:
        ordering = ('idUsuario', )

class Genero(models.Model):
    nombre = models.TextField(verbose_name='Genero')
    def __str__(self):
        return self.nombre
    
    class Meta:
        ordering = ('nombre', )

class Pelicula(models.Model):
    idPelicula = models.TextField(primary_key=True)
    
    titulo = models.TextField(verbose_name='Título', )
    director = models.TextField(verbose_name='Director')
    idIMBD = models.TextField(verbose_name='id en IMBD')
    generos = models.ManyToManyField(Genero)
    puntuaciones = models.ManyToManyField(Usuario, through='Puntuacion')


    def __str__(self):
        return self.titulo
    
    class Meta:
        ordering = ('titulo', )

PUNTUACIONES = [(x, str(x)) for x in range(10, 51, 5)]


class Puntuacion(models.Model):
    idUsuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    idPelicula = models.ForeignKey(Pelicula,on_delete=models.CASCADE)
    puntuacion = models.IntegerField(   
        verbose_name='Puntuación',
        validators=[
            MinValueValidator(10),
            MaxValueValidator(50)
        ],
        choices=PUNTUACIONES
    )       
    
    def __str__(self):
        return (str(self.puntuacion))
    
    class Meta:
        ordering=('idPelicula','idUsuario',)