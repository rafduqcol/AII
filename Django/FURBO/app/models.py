from django.db import models

# Create your models here.

class Temporada(models.Model):
    anyo = models.PositiveSmallIntegerField()
    
    def __str__(self):
        return self.anyo
    
class Jornada(models.Model):
    numero = models.PositiveSmallIntegerField()
    fecha = models.CharField(max_length=20)
    temporada = models.ForeignKey(Temporada, on_delete=models.CASCADE)
    
    def __str__(self):
        return 'jornada ' + self.numero + ' de la temporada ' + self.temporada
    
class Equipo(models.Model):
    nombre = models.CharField(max_length=30, unique=True)
    anyo_fundacion = models.PositiveSmallIntegerField(default=0)
    estadio = models.CharField(max_length=30)
    aforo = models.PositiveIntegerField(default=0)
    direccion = models.TextField()
    
    def __str__(self):
        return self.nombre 
    
class Partido(models.Model):
    equipo_local = models.ForeignKey(Equipo, on_delete=models.CASCADE, related_name='equipo_local')
    equipo_visitante = models.ForeignKey(Equipo, on_delete=models.CASCADE, related_name='equipo_visitante')
    goles_local = models.PositiveSmallIntegerField()
    goles_visitante = models.PositiveSmallIntegerField()
    jornada = models.ForeignKey(Jornada, on_delete=models.CASCADE)
    
    def __str__(self):
        return self.equipo_local + ' vs ' + self.equipo_visitante