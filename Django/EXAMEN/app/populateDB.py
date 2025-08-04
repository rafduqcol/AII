from app.models import Usuario, Pelicula, Puntuacion, Genero
from datetime import datetime
import csv

path = "data"

def populate():
    populateUsers()
    populateMovies()
    populateRatings()

def populateUsers():
    Usuario.objects.all().delete()
    lista = []
    with open(path + "\\ratings.csv", "r", newline='', encoding='utf-8') as fileobj:
        reader = csv.reader(fileobj, quotechar='"')  # Maneja las comillas correctamente
        for row in reader:
            if len(row) >= 1:  # Asegúrate de que la línea contiene datos
                u = Usuario(idUsuario=row[0])
                lista.append(u)

    Usuario.objects.bulk_create(lista)

def populateMovies():
    Pelicula.objects.all().delete()

    with open(path + "\\movies2.csv", "r", newline='', encoding='utf-8') as fileobj:
        reader = csv.reader(fileobj, quotechar='"')  # Asegúrate de que las comas dentro de las comillas se manejen bien
        for row in reader:
            try:
                id_imdb = int(row[3].strip('"'))  # Convertir a entero, quitando comillas
            except ValueError:
                id_imdb = None  # Si no es un valor válido, asignamos None

            generos = row[4].split(',')  # Obtener los géneros
            lista_generos = []  # Lista para almacenar los géneros de la película

            # Crear o conseguir los géneros
            for nombre_genero in generos:
                nombre_genero = nombre_genero.strip()
                if nombre_genero == "":
                    nombre_genero = "No tiene genero"  # Nombre de género por defecto si está vacío
                genero, created = Genero.objects.get_or_create(nombre=nombre_genero)
                lista_generos.append(genero)  # Añadir género a la lista

            # Usar get_or_create para evitar duplicados de idPelicula
            pelicula, created = Pelicula.objects.get_or_create(
                idPelicula=row[0],
                defaults={  # Solo asignamos estos valores si la película se crea
                    'titulo': row[1],
                    'director': row[2],
                    'idIMBD': id_imdb
                }
            )

            # Asignar géneros a la película
            pelicula.generos.set(lista_generos)  # Usamos set() para asignar la relación ManyToMany

            # Si la película fue creada, no es necesario hacer nada más
            # Si la película ya existía, actualizamos los géneros
            if not created:
                pelicula.save()  # Forzar la actualización de la relación ManyToMany

def populateRatings():
    # Eliminar todas las puntuaciones existentes
    Puntuacion.objects.all().delete()

    lista = []
    with open(path + "\\ratings.csv", "r", newline='', encoding='utf-8') as fileobj:
        # Usamos csv.reader para manejar correctamente las comas dentro de las comillas
        reader = csv.reader(fileobj, delimiter='\t', quotechar='"')  # Usamos '\t' como delimitador para archivos TSV y quotechar para manejar comillas
        for row in reader:
            # Comprobar si la línea tiene el número esperado de columnas
            if len(row) < 3:
                print(f"Línea incompleta: {','.join(row)}")
                continue  # Si la línea es incompleta, la saltamos

            try:
                # Obtener los objetos de Usuario y Pelicula por sus ids
                usuario = Usuario.objects.get(idUsuario=row[0])
                pelicula = Pelicula.objects.get(idPelicula=row[1])
                
                # Crear la instancia de Puntuacion
                puntuacion = Puntuacion(idUsuario=usuario, idPelicula=pelicula, puntuacion=int(row[2]))
                lista.append(puntuacion)

            except Usuario.DoesNotExist:
                print(f"Usuario con id {row[0]} no encontrado.")
            except Pelicula.DoesNotExist:
                print(f"Pelicula con id {row[1]} no encontrada.")
            except ValueError:
                print(f"Valor de puntuación inválido en la línea: {','.join(row)}")

    # Insertar las puntuaciones de una sola vez
    Puntuacion.objects.bulk_create(lista)
