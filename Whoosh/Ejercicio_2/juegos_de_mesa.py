#encoding:utf-8

from bs4 import BeautifulSoup
import urllib.request
from tkinter import *
from tkinter import messagebox
import re, shutil
from whoosh.index import create_in,open_dir
from whoosh.fields import Schema, TEXT, NUMERIC, KEYWORD, ID
from whoosh.qparser import QueryParser
from whoosh import qparser, query

PAGINAS = 1  #número de páginas

import os, ssl
if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
getattr(ssl, '_create_unverified_context', None)):
    ssl._create_default_https_context = ssl._create_unverified_context

dirindex="Ejercicio_2/Index"

def cargar():
    respuesta = messagebox.askyesno(title="Confirmar",message="Esta seguro que quiere recargar los datos. \nEsta operación puede ser lenta")
    if respuesta:
        crear_index()
        
def extraer_juegos():
    lista = []
    url = "https://zacatrus.es/juegos-de-mesa.html?p="
    for num_pag in range(1, PAGINAS+1):
        url_pag = url + str(num_pag)
        f = urllib.request.urlopen(url_pag)
        s = BeautifulSoup(f, "lxml")
        juegos = s.find_all("li", class_="item product product-item")
        for j in juegos:
            url_juego = j.find("div", class_="product-item-info").find("a")["href"]
            f2  = urllib.request.urlopen(url_juego)
            s2 = BeautifulSoup(f2, "lxml")
            
            titulo = s2.find("span", class_="base").string.strip()
            
            precio = s2.find("span", class_="price").string.strip()
            precio = precio.replace('€', '').replace('\xa0', '').strip()

            precio = float(precio.replace(',','.'))

            datos = s2.find("div", class_="trs")
            if datos:
                if datos.find("div",  attrs={"data-th": "Temática"}):
                    tematicas = datos.find("div", attrs={"data-th": "Temática"}).string.strip()
                else:
                    tematicas = "No disponible"
                
                if datos.find("div", attrs={"data-th": "Complejidad"}):
                    complejidad = datos.find("div", attrs={"data-th": "Complejidad"}).string.strip()   
                else:
                    complejidad = "No disponible"
            
                if datos.find("div", attrs={"data-th": "Núm. jugadores"}):  
                    num_jugadores = datos.find("div",  attrs={"data-th": "Núm. jugadores"}).string.strip()
                else: 
                    num_jugadores = "No disponible"
                
            d1 = s2.find("div", class_="product attribute description")
            if d1:
                    detalles = d1.find("div",class_="value")
                    if detalles.div:
                        detalles = detalles.div
                    detalles = " ".join(list(detalles.stripped_strings))
            else: 
                detalles = "No disponible"
            lista.append((titulo, precio, tematicas, complejidad, num_jugadores, detalles))
    return lista
            
def crear_index():
    sch = Schema(titulo=TEXT(stored=True), precio=NUMERIC(stored=True,numtype=float),
                 tematicas=KEYWORD(stored=True,commas=True,lowercase=True), 
                 complejidad=KEYWORD(stored=True, commas = True), num_jugadores=KEYWORD(stored=True,commas=True), 
                 detalles=TEXT(stored=True))
    
    if os.path.exists(dirindex):
        shutil.rmtree(dirindex)
    os.mkdir(dirindex)
    
    ix = create_in(dirindex, schema = sch)
    writer = ix.writer()
    juegos = extraer_juegos()
    for j in juegos:
        writer.add_document(titulo = j[0], precio = j[1], tematicas = j[2], 
                            complejidad = j[3], num_jugadores = j[4], detalles = j[5])
    writer.commit()
    messagebox.showinfo("Fin", "Índice creado correctamente con " + str(ix.reader().doc_count()) + " juegos de mesa")

def listar(result):
    v = Toplevel()
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width=150, yscrollcommand=sc.set)
    for row in result:
        s = 'TITULO: ' + row['titulo']
        lb.insert(END, s)
        s = 'PRECIO: ' + str(row['precio']) + '€'
        lb.insert(END, s)
        s = 'TEMATICAS: ' + row['tematicas']
        lb.insert(END, s)
        s = 'COMPLEJIDAD: ' + row['complejidad']
        lb.insert(END, s)
        s = 'NUMERO DE JUGADORES: ' + row['num_jugadores']
        lb.insert(END, s)
        s = 'DETALLES: ' + row['detalles']
        lb.insert(END, s)
        lb.insert(END, "------------------------------------------------------------------")
    lb.pack(side=LEFT, fill=BOTH)
    sc.config(command=lb.yview)
        
#Buscar por detalles exactos
def buscar_detalles():
    def listar_detalles(event):
        ix = open_dir(dirindex)
        with ix.searcher() as searcher:
            query = QueryParser("detalles", ix.schema).parse('"'+ str(entry.get())+ '"')
            results = searcher.search(query, limit=10)
            listar(results)
    v = Toplevel()
    lb = Label(v, text="Introduce detalles:")
    lb.pack()
    entry = Entry(v)
    entry.bind("<Return>", listar_detalles)
    entry.pack()

#Busca por una temática, poner en lower case 
def buscar_tematicas():
    def listar_tematicas(event):
        ix = open_dir(dirindex)
        with ix.searcher() as searcher:
            entrada = str(entry.get().lower())
            query = QueryParser("tematicas", ix.schema).parse('"'+entrada+'"')
            results = searcher.search(query, limit=10)
            listar(results)
    v = Toplevel()
    lb = Label(v, text="Introduce temáticas:")
    lb.pack()
    entry = Entry(v)
    entry.bind("<Return>", listar_tematicas)
    entry.pack()
    
#Busca por precio inferior, los floats importante poner . en vez de ,
def buscar_precio_inferior():
    def listar_precio_inferior(event):
        if not re.match('\d+\.\d+', entry.get().strip()):
            messagebox.showinfo("ERROR", "Formato incorrecto (ddd.ddd)")
            return
        ix = open_dir(dirindex)
        myquery='[TO '+ str(entry.get()) + '}'

        with ix.searcher() as searcher:
            query = QueryParser("precio", ix.schema).parse(myquery)
            results = searcher.search(query, limit=None)
            listar(results)
    v = Toplevel()
    lb = Label(v, text="Introduce precio:")
    lb.pack()
    entry = Entry(v)
    entry.bind("<Return>", listar_precio_inferior)
    entry.pack()

#Busca por número de jugadores 
def buscar_num_jugadores():
    def listar_num_jugadores(event):
        if not re.match('\d+', entry.get().strip()):
            messagebox.showinfo("ERROR", "Formato incorrecto (dd)")
            return
        ix = open_dir(dirindex)
        with ix.searcher() as searcher:
            query = QueryParser("num_jugadores", ix.schema).parse(str('"' + entry.get())+'"')
            results = searcher.search(query, limit=None)
            listar(results) 
    v = Toplevel()
    lb = Label(v, text="Introduce numero de jugadores:")
    lb.pack()
    entry = Entry(v)
    entry.bind("<Return>", listar_num_jugadores)
    entry.pack()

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
    buscarmenu.add_command(label="Detalles", command=buscar_detalles)
    buscarmenu.add_command(label="Temáticas", command=buscar_tematicas)
    buscarmenu.add_command(label="Precio", command=buscar_precio_inferior)
    buscarmenu.add_command(label="Jugadores", command=buscar_num_jugadores)
    
    menubar.add_cascade(label="Buscar", menu=buscarmenu)
        
    root.config(menu=menubar)
    root.mainloop()


if __name__ == "__main__":
    ventana_principal()