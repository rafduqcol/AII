# Imports

from datetime import datetime
from bs4 import BeautifulSoup
import urllib.request
from tkinter import *
from tkinter import messagebox
import re, shutil
from whoosh.index import create_in,open_dir
from whoosh.fields import Schema, TEXT, NUMERIC, KEYWORD, ID, DATETIME
from whoosh.qparser import QueryParser, MultifieldParser
from whoosh import qparser, query
import locale
import os, ssl
from bs4 import BeautifulSoup


# Grupo formado por: Hugo Borrego, Rafael Duque y Javier Rodriguez
# Creemos que hemos completado todos los apartados satisfactoriamente


# lineas para evitar error SSL
if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
getattr(ssl, '_create_unverified_context', None)):
    ssl._create_default_https_context = ssl._create_unverified_context


dirindex = "Index"

def extraer_datos():
    lista=[]
    
    for p in range(1,4):
        req = urllib.request.Request("https://sevilla.cosasdecome.es/eventos/filtrar?pg="+str(p), headers={'User-Agent': 'Mozilla/5.0'})
        f = urllib.request.urlopen(req)
        s = BeautifulSoup(f, 'lxml')     
        
        l = s.find_all('div',class_='post-details')

        for i in l:
            titulo = i.a.string.strip()
                        
            req1 = urllib.request.Request(i.a['href'], headers={'User-Agent': 'Mozilla/5.0'})
            f1 = urllib.request.urlopen(req1)
            s1 = BeautifulSoup(f1, 'lxml')
            l1 = s1.find('section',class_='post-content')
            
            lugar = l1.find('div',class_='block-elto lugar')
            if lugar:
                lugar = "".join(lugar.find('div', class_='value').p.stripped_strings)
            else:
                lugar = "Desconocido"
            
            poblacion = l1.find('div',class_='block-elto poblacion')
            if poblacion:
                poblacion = poblacion.find('div', class_='value').a.string.strip()
            else:
                poblacion = "Desconocido"
                
            fechas = l1.find('div',class_='block-elto fechas')
            if fechas:
                fechas = fechas.i.next_sibling.strip()
                fechas = re.findall('\d{2}/\d{2}/\d{4}', fechas)
                fecha_inicio = fechas[0]
                if (len(fechas)>1):
                    fecha_fin = fechas[1]
                else:
                    fecha_fin = fecha_inicio
            else:
                fecha_inicio = None
                fecha_fin = None
                
            fecha_inicio = datetime.strptime(fecha_inicio, "%d/%m/%Y")
            fecha_fin = datetime.strptime(fecha_fin, "%d/%m/%Y")
            
            hora = l1.find('div',class_='block-elto hora')
            if hora:
                hora = list(hora.find('div', class_='value').strings)[1].strip()
            else:
                hora = "Desconocido"
                     
            categorias = l1.find('div',class_='block-elto categoria')
            if categorias:
                cat = categorias.find_all('div', class_='value')
                categorias = cat[0].a.string.strip()
                for i in range(1,len(cat)):
                    categorias = categorias + ',' + cat[i].a.string.strip()
            else:
                categorias = "Desconocido"
                
            descripcion = l1.find('div',class_='block-elto descripcion')
            if descripcion:
                descripcion = descripcion.find('div', class_='value').text.strip()
            else:
                descripcion = "Desconocido"

            lista.append((titulo,lugar,poblacion,fecha_inicio,fecha_fin,hora,categorias,descripcion))  
    return(lista)

def almacenar_datos():
    schema = Schema(
        titulo=TEXT(stored=True, phrase=True),
        lugar=TEXT(stored=True, phrase=False),
        poblacion=TEXT(stored=True, phrase=False),
        fecha_inicio=DATETIME(stored=True),
        fecha_fin=DATETIME(stored=True),
        hora=TEXT(stored=True, phrase=False),
        categorias=KEYWORD(stored=True, commas=True, lowercase=True),
        descripcion=TEXT(stored=True, phrase=True),
        url=ID(stored=True, unique=True)
    )
    
    if os.path.exists("Index"):
        shutil.rmtree("Index")
    os.mkdir("Index")
    
    ix = create_in("Index", schema=schema)
    writer = ix.writer()
    
    lista = extraer_datos()
    i = 0
    for evento in lista: 
        titulo, lugar, poblacion, fecha_inicio, fecha_fin, hora, categorias, descripcion = evento
        writer.add_document(
            titulo=titulo,
            lugar=lugar,
            poblacion=poblacion,
            fecha_inicio=fecha_inicio,
            fecha_fin=fecha_fin,
            hora=hora,
            categorias=categorias,
            descripcion=descripcion,
            url=f"url_{i}" 
        )
        i += 1 
    writer.commit()
    messagebox.showinfo("Indexing Complete", f"{i} events have been indexed successfully.")

#Apartado a
def buscar_por_poblacion():
    def listar_por_poblacion():
        ix = open_dir(dirindex)
        with ix.searcher() as searcher:

            query = QueryParser("poblacion", ix.schema).parse('"'+str(entry.get())+'"' )
            results = searcher.search(query)
            imprimir_lista(results)

    v = Toplevel()
    v.title("Búsqueda por población")
    l = Label(v, text="Seleccione la población a buscar:")
    l.pack(side=LEFT)
    
    ix = open_dir(dirindex)      
    with ix.searcher() as searcher:
        lista_poblacion = [i.decode('utf-8') for i in searcher.lexicon('poblacion')]
    
    entry = Spinbox(v, values=lista_poblacion, state="readonly")
    entry.pack(side=LEFT)
    
    b = Button(v, text="Buscar", command=listar_por_poblacion)
    b.pack(side=LEFT)

# Apartado b
def buscar_por_categoria_descripcion():
    def listar_por_categoria_descripcion():
        ix = open_dir(dirindex)  
        with ix.searcher() as searcher:
            categoria = str(entry.get())  
            frase = str(en1.get()) 

            query = QueryParser("categorias", ix.schema, group=qparser.OrGroup).parse(
                f'categorias:"{categoria}" AND NOT descripcion:"{frase}"'
            )
            
            results = searcher.search(query)
            imprimir_lista2(results)
                
    v = Toplevel()
    v.title("Búsqueda por Categoría y Descripción")

    l = Label(v, text="Seleccione la categoría a buscar:")
    l.pack(side=LEFT)

    ix = open_dir(dirindex)      
    with ix.searcher() as searcher:
        lista_categorias = [i.decode('utf-8') for i in searcher.lexicon('categorias')]

    entry = Spinbox(v, values=lista_categorias, state="readonly")
    entry.pack(side=LEFT)

    l1 = Label(v, text="Escriba palabras de la descripción a excluir:")
    l1.pack(side=LEFT)

    en1 = Entry(v, width=50)
    en1.pack(side=LEFT)

    b = Button(v, text="Buscar", command=listar_por_categoria_descripcion)
    b.pack(side=LEFT)
    
    
# Apartado c Busca un evento cuya fecha de inicio sea anteriol a la fecha introducida y cuya fecha de fin sea psoterior a la fecha introducida ademas de que el titulo sea igual a la frase introducida
def buscar_por_fecha_titulo():
    def listar_por_fecha_titulo():
        ix = open_dir(dirindex)
        with ix.searcher() as searcher:
            fecha = str(en.get())
            titulo = str(en1.get())
            query = QueryParser("fecha_inicio", ix.schema).parse(f'[0001-01-01 TO {fecha}]')
            query2 = QueryParser("fecha_fin", ix.schema).parse(f'[{fecha} TO 9999-12-31]')
            query3 = QueryParser("titulo", ix.schema).parse(f'"{titulo}"')
            results = searcher.search(query & query2 & query3)
            imprimir_lista(results)
    v = Toplevel()
    v.title("Búsqueda por Fecha y Título")
    l = Label(v, text="Introduzca la fecha en formato(aaaammdd):")
    l.pack(side=LEFT)
    en = Entry(v)
    en.pack(side=LEFT)
    l1 = Label(v, text="Introduzca el título del evento:")
    l1.pack(side=LEFT)
    en1 = Entry(v)
    en1.pack(side=LEFT)
    b = Button(v, text="Buscar", command=listar_por_fecha_titulo)
    b.pack(side=LEFT)
    
    
 
def modificar_fecha():
    def modificar():
        if(not re.match("\d{8}",en1.get())):
            messagebox.showinfo("Error", "Formato del rango de fecha incorrecto")
            return
        ix = open_dir(dirindex)
        with ix.searcher() as searcher:
            fechaNueva = str(en.get())
            fechaACambiar = str(en1.get())
            query = QueryParser("fecha_inicio", ix.schema).parse(f'[0001-01-01 TO {fechaACambiar}]')
            query2 = QueryParser("fecha_fin", ix.schema).parse(f'[{fechaACambiar} TO 9999-12-31]')           
            results = searcher.search(query & query2)
            writer = ix.writer()
            imprimir_lista(results)
            
            for row in results:
                print(row['titulo'])
                writer.update_document(
                    titulo=row['titulo'],
                    lugar=row['lugar'],
                    poblacion=row['poblacion'],
                    fecha_inicio=datetime.strptime(fechaNueva, "%d/%m/%Y"),
                    fecha_fin=datetime.strptime(fechaNueva, "%d/%m/%Y"),
                    hora=row['hora'],
                    categorias=row['categorias'],
                    descripcion=row['descripcion'],
                    url=row['url']
                )
            writer.commit()
            messagebox.showinfo("Modificación", "Fecha de inicio y fin modificadas")
    v = Toplevel()
    v.title("Modificar Fecha Estreno")
    l = Label(v, text="Introduzca la fecha que quieres cambiar:")
    l.pack(side=LEFT)
    en = Entry(v)
    en.pack(side=LEFT)
    l1 = Label(v, text="Introduzca nuevo valor:")
    l1.pack(side=LEFT)
    en1 = Entry(v)
    en1.pack(side=LEFT)
    bt = Button(v, text='Modificar', command=modificar)
    bt.pack(side=LEFT)


             
# Apartado e
def buscar_por_hora():
    ix = open_dir(dirindex)
    with ix.searcher() as searcher:
        query = QueryParser("hora", ix.schema).parse('[20 TO 23]')
        results = searcher.search(query)
        imprimir_lista3(results)




## Listados -------------------------------------------------------------------------
def imprimir_lista(result):
    v = Toplevel()
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width=150, yscrollcommand=sc.set)
    for row in result:
        s = 'TITULO: ' + row['titulo']
        lb.insert(END, s)
        s = 'LUGAR: ' + row['lugar']
        lb.insert(END, s)
        s = 'POBLACION: ' + row['poblacion']
        lb.insert(END, s)
        s = 'FECHA INICIO: ' + row['fecha_inicio'].strftime("%d/%m/%Y")
        lb.insert(END, s)
        s = 'FECHA FIN: ' + row['fecha_fin'].strftime("%d/%m/%Y")
        lb.insert(END, s)
        s = 'HORA: ' + row['hora']
        lb.insert(END, s)
        s = 'CATEGORIAS: ' + row['categorias']
        lb.insert(END, s)
        s = 'DESCRIPCION: ' + row['descripcion']
        lb.insert(END, s)
        lb.insert(END, "------------------------------------------------------------------")
    lb.pack(side=LEFT, fill=BOTH)
    sc.config(command=lb.yview)
    
def imprimir_lista2(result):   
    v = Toplevel()
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width=150, yscrollcommand=sc.set)
    for row in result:
        s = 'TITULO: ' + row['titulo']
        lb.insert(END, s)
        s = 'POBLACION: ' + row['poblacion']
        lb.insert(END, s)
        s = 'CATEGORIAS: ' + row['categorias']
        lb.insert(END, s)
        s = 'DESCRIPCION: ' + row['descripcion']
        lb.insert(END, s)
        s = 'fecha_inicio: ' + row['fecha_inicio'].strftime("%d/%m/%Y")
        lb.insert(END, s)
        s = 'fecha_fin: ' + row['fecha_fin'].strftime("%d/%m/%Y")
        lb.insert(END, "------------------------------------------------------------------")
    lb.pack(side=LEFT, fill=BOTH)
    sc.config(command=lb.yview) 

def imprimir_lista3(result):
    v = Toplevel()
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width=150, yscrollcommand=sc.set)
    for row in result:
        s = 'TITULO: ' + row['titulo']
        lb.insert(END, s)
        s = 'LUGAR: ' + row['lugar']
        lb.insert(END, s)
        s = 'HORA: ' + row['hora']
        lb.insert(END, s)
        lb.insert(END, "------------------------------------------------------------------")
    lb.pack(side=LEFT, fill=BOTH)
    sc.config(command=lb.yview)


    
def ventana_principal():
    
    def listar_todo():
        ix=open_dir(dirindex)
        with ix.searcher() as searcher:
            results = searcher.search(query.Every(),limit=None)
            imprimir_lista(results)
          
    raiz = Tk()
    raiz.title("EXAMEN 2 WHOOSH")
    raiz.geometry("640x640")
    raiz.config(bg="purple")

    menu = Menu(raiz)
    raiz.config(menu=menu)

    menuDatos = Menu(menu,tearoff=0)
    menu.add_cascade(label="Datos", menu=menuDatos)
    menuDatos.add_command(label="Cargar",command=almacenar_datos)
    menuDatos.add_command(label="Listar", command=listar_todo)
    menuDatos.add_command(label="Salir",command=raiz.quit)

    menuBuscar = Menu(menu,tearoff=0)
    menu.add_cascade(label="Buscar y modificar", menu=menuBuscar)
    menuBuscar.add_command(label="Por Población",command=buscar_por_poblacion)
    menuBuscar.add_command(label="Por Categoría y Descripción",command=buscar_por_categoria_descripcion)
    menuBuscar.add_command(label="Por Fecha y Título",command=buscar_por_fecha_titulo)
    menuBuscar.add_command(label="Modificar Fecha",command=modificar_fecha)
    menuBuscar.add_command(label="Eventos de la noche",command=buscar_por_hora)



    raiz.mainloop()


if __name__ == "__main__":
    ventana_principal()