from django.db import models

# Create your models here.

class Uva(models.Model):
    idUva = models.AutoField(primary_key=True, unique=True)
    nombre = models.CharField(max_length=30, unique=True)

    def __str__(self):
        return self.nombre
    
class Pais(models.Model):
    idPais = models.AutoField(primary_key=True, unique=True)
    nombre = models.CharField(max_length=30, unique=True)

    def __str__(self):
        return self.nombre

class Denominacion(models.Model):
    idDenominacion = models.AutoField(primary_key=True, unique=True)
    nombre = models.CharField(max_length=30, unique=True)
    pais = models.ForeignKey(Pais, on_delete=models.CASCADE)

    def __str__(self):
        return self.nombre
    
class Vino(models.Model):
    idVino = models.AutoField(primary_key=True, unique=True)
    nombre = models.CharField(max_length=30, unique=True)
    precio = models.DecimalField(max_digits=6, decimal_places=2)
    denominacion = models.ForeignKey(Denominacion, on_delete=models.CASCADE)
    uvas = models.ManyToManyField(Uva)
    
    def __str__(self):
        return self.nombre