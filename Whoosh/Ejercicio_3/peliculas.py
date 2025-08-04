#encoding:utf-8

from datetime import datetime
from bs4 import BeautifulSoup
import urllib.request
from tkinter import *
from tkinter import messagebox
import re, shutil
from whoosh.index import create_in,open_dir
from whoosh.fields import Schema, TEXT, NUMERIC, KEYWORD, ID, DATETIME
from whoosh.qparser import QueryParser, MultifieldParser, OrGroup
from whoosh import qparser, query

PAGINAS = 1  #número de páginas
dirindex="Ejercicio_3\Index"

import os, ssl
if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
getattr(ssl, '_create_unverified_context', None)):
    ssl._create_default_https_context = ssl._create_unverified_context

dirindex="Ejercicio_3/Index"

def cargar():
    respuesta = messagebox.askyesno(title="Confirmar",message="Esta seguro que quiere recargar los datos. \nEsta operación puede ser lenta")
    if respuesta:
        crear_index()

def extraer_peliculas():
    lista_peliculas = []
        
    for i in range(1,4):
        lista_pagina = extraer_pelicula("https://www.elseptimoarte.net/estrenos/2024/"+str(i))
        lista_peliculas.extend(lista_pagina)
        
    return lista_peliculas 

def extraer_pelicula(url):
    
    lista =[]
    
    f = urllib.request.urlopen(url)
    s = BeautifulSoup(f, "lxml")
    lista_link_peliculas = s.find("ul", class_="elements")
    if lista_link_peliculas: 
        lista_link_peliculas = s.find("ul", class_="elements").find_all("li")
    else:
        lista_link_peliculas = []
    for link_pelicula in lista_link_peliculas:
        url_detalle = link_pelicula.a['href']
        f = urllib.request.urlopen("https://www.elseptimoarte.net/"+url_detalle)
        s = BeautifulSoup(f, "lxml")
        aux = s.find("main", class_="informativo").find_all("section",class_="highlight")
        datos = aux[0].div.dl
        titulo_original = datos.find("dt",string="Título original").find_next_sibling("dd").string.strip()
        if (datos.find("dt",string="Título")):
            titulo = datos.find("dt",string="Título").find_next_sibling("dd").string.strip()
        else:
            titulo = titulo_original      
        if(datos.find("dt",string="País")):
            pais = "".join(datos.find("dt",string="País").find_next_sibling("dd").stripped_strings)
        else:
            pais="Desconocido"
        fecha = datetime.strptime(datos.find("dt",string="Estreno en España").find_next_sibling("dd").string.strip(), '%d/%m/%Y')
        
        sinopsis = aux[1].div.text.strip()
        
        generos_director = s.find("div",id="datos_pelicula")
        generos = "".join(generos_director.find("p",class_="categorias").stripped_strings)
        director = "".join(generos_director.find("p",class_="director").stripped_strings)
           
        lista.append((titulo,titulo_original,pais,fecha,director,generos,sinopsis,url_detalle))
        
    return lista

def crear_index():
    
    sch = Schema(titulo=TEXT(stored=True,phrase=False), titulo_original=TEXT(stored=True,phrase=False),
                   pais=KEYWORD(stored=True,commas=True,lowercase=True), fecha=DATETIME(stored=True),
                   director=KEYWORD(stored=True,commas=True,lowercase=True), generos=KEYWORD(stored=True,commas=True,lowercase=True), 
                   sinopsis=TEXT(stored=True,phrase=False), url=ID(stored=True,unique=True))
    
    if os.path.exists(dirindex):
        shutil.rmtree(dirindex)
    os.mkdir(dirindex)
    
    ix = create_in(dirindex, schema = sch)
    writer = ix.writer()
    i=0
    lista=extraer_peliculas()
    for pelicula in lista:
        writer.add_document(titulo=str(pelicula[0]), titulo_original=str(pelicula[1]), pais=str(pelicula[2]), 
                            fecha=pelicula[3], director=str(pelicula[4]), generos=str(pelicula[5]), sinopsis=str(pelicula[6]), 
                            url=str(pelicula[7]))    
        i+=1
    writer.commit()
    messagebox.showinfo("Fin de indexado", "Se han indexado "+str(i)+ " películas")     

def listar(result):
    v = Toplevel()
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width=150, yscrollcommand=sc.set)
    for row in result:
        s = 'TITUOLO: ' + row['titulo'] 
        lb.insert(END, s)
        s = 'TITULO ORIGINAL: ' + row['titulo_original']
        lb.insert(END, s)
        s = 'FECHA ESTRENO: ' + row['fecha'].strftime("%Y/%m/%d")
        lb.insert(END, s)
        s = 'PAISES: ' + row['pais']
        lb.insert(END, s)
        s = 'GENERO: ' + row['generos']
        lb.insert(END, s)
        s = 'DIRECTOR: ' + row['director']
        lb.insert(END, s)
        s = 'SINOPSIS: ' + row['sinopsis']
        lb.insert(END, s)
        s = 'URL: ' + row['url']
        lb.insert(END, s)
        lb.insert(END, "-------------------------------------------------")
    lb.pack(side=LEFT, fill=BOTH)
    sc.config(command=lb.yview)
 
#Busca una palabra de las introducidas en el campo de texto en el título o la sinopsis de las películas
def buscar_titulo_o_sinopsis():
    def listar_titulo_o_sinopsis(event):
        ix = open_dir(dirindex)
        with ix.searcher() as searcher:
            query = MultifieldParser(["titulo", "sinopsis"], ix.schema).parse(str(entry.get()))
            results = searcher.search(query)
            listar(results)
    v = Toplevel()
    lb = Label(v, text="Introduzca el título o la sinopsis de la película")
    lb.pack()
    entry = Entry(v)
    entry.bind("<Return>", listar_titulo_o_sinopsis)
    entry.pack()
    
def buscar_generos():
    def listar_generos(event):
        ix = open_dir(dirindex)
        with ix.searcher() as searcher:
            query = QueryParser("generos", ix.schema).parse('"'+ str(entry.get())+ '"')
            results = searcher.search(query, limit=20)
            listar(results)
    v = Toplevel()
    lb = Label(v, text="Introduzca el género de la película")
    lb.pack()
    entry = Entry(v)
    entry.bind("<Return>", listar_generos)
    entry.pack()

def buscar_rango_fecha():
    def listar_rango_fecha(event):
        if(not re.match("\d{8}\s+\d{8}",entry.get())):
            messagebox.showinfo("Error", "Formato del rango de fecha incorrecto")
            return
        ix = open_dir(dirindex)
        fecha1 = str(entry.get()).split("-")[0]
        fecha2 = str(entry.get()).split("-")[1]
        myquery = '['+ fecha1 + ' TO ' + fecha2 +']'
        print(myquery)
        print(fecha1)

        with ix.searcher() as searcher:
            query = QueryParser("fecha", ix.schema).parse(myquery)
            results = searcher.search(query, limit=20)
            listar(results)
    v = Toplevel()
    lb = Label(v, text="Introduzca la fecha (AAAAMMDD-AAAAMMDD)")
    lb.pack()
    entry = Entry(v)
    entry.bind("<Return>", listar_rango_fecha)
    entry.pack()
def modificar_fecha():
    def modificar():
        #comprobamos el formato de la entrada
        if(not re.match("\d{8}",en1.get())):
            messagebox.showinfo("Error", "Formato del rango de fecha incorrecto")
            return
        ix=open_dir(dirindex)
        lista=[]    
        with ix.searcher() as searcher:
            query = QueryParser("titulo", ix.schema).parse(str(en.get()))
            results = searcher.search(query, limit=None) 
            
            v = Toplevel()
            v.title("Listado de Películas a Modificar")
            v.geometry('800x150')
            sc = Scrollbar(v)
            sc.pack(side=RIGHT, fill=Y)
            lb = Listbox(v, yscrollcommand=sc.set)
            lb.pack(side=BOTTOM, fill = BOTH)
            sc.config(command = lb.yview)
            for r in results:
                lb.insert(END,r['titulo'])
                lb.insert(END,r['fecha'])
                lb.insert(END,'')
                lista.append(r) 
                
        respuesta = messagebox.askyesno(title="Confirmar",message="Esta seguro que quiere modificar las fechas de estrenos de estas peliculas?")
        if respuesta:
            writer = ix.writer()
            for r in lista:
                writer.update_document(url=r['url'], fecha=datetime.strptime(str(en1.get()),'%Y%m%d'), 
                                       titulo=r['titulo'], titulo_original=r['titulo_original'], pais=r['pais'], 
                                       director=r['director'], generos=r['generos'], sinopsis=r['sinopsis'])
            writer.commit()
    
    v = Toplevel()
    v.title("Modificar Fecha Estreno")
    l = Label(v, text="Introduzca Título Película:")
    l.pack(side=LEFT)
    en = Entry(v)
    en.pack(side=LEFT)
    l1 = Label(v, text="Introduzca Fecha Estreno AAAAMMDD:")
    l1.pack(side=LEFT)
    en1 = Entry(v)
    en1.pack(side=LEFT)
    bt = Button(v, text='Modificar', command=modificar)
    bt.pack(side=LEFT)
  
def ventana_principal():      
    def listar_todo():
        ix=open_dir(dirindex)
        with ix.searcher() as searcher:
            results = searcher.search(query.Every(),limit=None)
            listar(results) 
     
    root = Tk()
    root.geometry("150x100")

    menubar = Menu(root)
    
    datosmenu = Menu(menubar, tearoff=0)
    datosmenu.add_command(label="Cargar", command=cargar)
    datosmenu.add_separator()   
    datosmenu.add_command(label="Listar", command=listar_todo)
    datosmenu.add_separator()   
    datosmenu.add_command(label="Salir", command=root.quit)
    
    menubar.add_cascade(label="Datos", menu=datosmenu)
    
    buscarmenu = Menu(menubar, tearoff=0)
    buscarmenu.add_command(label="Título o asunto", command=buscar_titulo_o_sinopsis)
    buscarmenu.add_command(label="Géneros", command=buscar_generos)
    buscarmenu.add_command(label="Rango de fecha", command=buscar_rango_fecha)
    buscarmenu.add_command(label="Editar fecha", command=modificar_fecha)
    
    menubar.add_cascade(label="Buscar", menu=buscarmenu)
        
    root.config(menu=menubar)
    root.mainloop()


if __name__ == "__main__":
    ventana_principal()