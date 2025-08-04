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
locale.setlocale(locale.LC_TIME, 'es_ES.UTF-8')  

PAGINAS = 1  
dirindex="Ejercicio_4\Index"

import os, ssl
if (not os.environ.get('PYTHONHTTPSVERIFY', '') and
getattr(ssl, '_create_unverified_context', None)):
    ssl._create_default_https_context = ssl._create_unverified_context

def cargar():
    respuesta = messagebox.askyesno(title="Confirmar",message="Esta seguro que quiere recargar los datos. \nEsta operación puede ser lenta")
    if respuesta:
        crear_index()

def extraer_recetas():
    import locale 
    locale.setlocale(locale.LC_TIME, "es_ES")
    url_receta = "https://www.recetasgratis.net/Recetas-de-Aperitivos-tapas-listado_receta-1_1.html"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'} 
    req = urllib.request.Request(url_receta, headers=headers) 
    f = urllib.request.urlopen(req) 
    s = BeautifulSoup(f, "lxml")
    lista=[]
    l= s.find_all("div", class_=['resultado','link'])
    for i in l:
        titulo = i.a.string.strip()
        comensales = i.find("span",class_="comensales")
        if comensales:
            comensales = int(comensales.string.strip())
        else:
            comensales=-1
        
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'} 
        req = urllib.request.Request(i.find('a')['href'], headers=headers) 

        f1 = urllib.request.urlopen(req)
        s1 = BeautifulSoup(f1,"lxml")
        autor = s1.find("div", class_='nombre_autor').a.string.strip()
        fecha = s1.find("div", class_='nombre_autor').find('span', class_="date_publish").string
        fecha = fecha.replace('Actualizado:','').strip()
        fecha = datetime.strptime(fecha, "%d %B %Y")
        introduccion = s1.find("div", class_="intro").text
        caracteristicas = s1.find("div", class_="properties inline")
        if caracteristicas:
            caracteristicas = caracteristicas.text.replace("Características adicionales:","")
            caracteristicas = ",".join([c.strip() for c in caracteristicas.split(",")] )     
        else:
            caracteristicas = "sin definir"
        lista.append((titulo, comensales, autor, fecha, caracteristicas,introduccion))
    return lista
    
def crear_index():
    sch = Schema(titulo=TEXT(stored=True), comensales=NUMERIC(stored=True, numtype=int), autor=ID(stored=True), 
                       fecha=DATETIME(stored=True), caracteristicas=KEYWORD(stored=True,commas=True) ,introduccion=TEXT(stored=True))          
    
    if os.path.exists(dirindex):
        shutil.rmtree(dirindex)
    os.mkdir(dirindex)
    
    ix = create_in(dirindex, schema = sch)
    writer = ix.writer()
    recetas = extraer_recetas()
    for r in recetas:
        writer.add_document(titulo=r[0], comensales=r[1], autor=r[2], fecha=r[3], caracteristicas=r[4], introduccion=r[5])
    writer.commit()
    messagebox.showinfo("Fin", "Índice creado correctamente con " + str(ix.reader().doc_count()) + " recetas")

def listar_recetas(cursor):
    v = Toplevel()
    v.title("RECETAS DE COCINA DE RECETAS GRATIS")
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width = 150, yscrollcommand=sc.set)
    for row in cursor:
        lb.insert(END,row['titulo'])
        if row['comensales'] > 0:
            lb.insert(END,"    Comensales: "+ str(row['comensales']))
        else:
            lb.insert(END,"    Comensales: "+ " sin definir")
        lb.insert(END,"    Autor: "+ row['autor'])
        lb.insert(END,"    Fecha: "+ datetime.strftime(row['fecha'],"%d/%m/%Y"))
        lb.insert(END,"    Caracteristicas: "+ row['caracteristicas'])
        lb.insert(END,"\n\n")
    lb.pack(side=LEFT,fill=BOTH)
    sc.config(command = lb.yview)
    
def buscar_titulo_o_introduccion():
    def listar_titulo_o_introduccion(event):
        ix=open_dir(dirindex)
        with ix.searcher() as searcher:
            query = MultifieldParser(["titulo", "introduccion"], ix.schema).parse('"'+ str(entry.get())+ '"')
            results = searcher.search(query, limit=3)
            listar_recetas(results)
            
    v = Toplevel()
    v.title("Buscar por Título o Introducción")
    lb = Label(v, text="Título o Introducción:")
    lb.pack()
    entry = Entry(v)
    entry.bind("<Return>", listar_titulo_o_introduccion)
    entry.pack()


def busca_rango_fechas():
    def listar_rango_fechas(event):
        if(not re.match(r"\d{4}\d{2}\d{2}-\d{4}\d{2}\d{2}", entry.get())):
            messagebox.showinfo("Error", "Formato del rango de fecha incorrecto")
            return
        ix = open_dir(dirindex)
        fecha1 = entry.get().split("-")[0]
        fecha2 = entry.get().split("-")[1]
        myquery = '['+ fecha1 + ' TO ' + fecha2 +']'

        with ix.searcher() as searcher:
            query = QueryParser("fecha", ix.schema).parse(myquery)
            results = searcher.search(query, limit=None)
            listar_recetas(results)
    v = Toplevel()
    lb = Label(v, text="Introduzca la fecha (AAAAMMDD-AAAAMMDD)")
    lb.pack()
    entry = Entry(v)
    entry.bind("<Return>", listar_rango_fechas)
    entry.pack()
    
def buscar_caracteristicas_y_titulo():
    def mostrar_lista():    
        with ix.searcher() as searcher:
            entrada = '"'+str(en.get())+'"' 
            query = QueryParser("titulo", ix.schema).parse('caracteristicas:'+ entrada +' '+str(en1.get()))
            results = searcher.search(query,limit=10)
            listar_recetas(results)
    
    v = Toplevel()
    v.title("Búsqueda por caracteristicas y Título")
    l = Label(v, text="Seleccione característica a buscar:")
    l.pack(side=LEFT)
    
    ix=open_dir(dirindex)      
    with ix.searcher() as searcher:
        lista_caracteristicas = [i.decode('utf-8') for i in searcher.lexicon('caracteristicas')]
    
    en = Spinbox(v, values=lista_caracteristicas, state="readonly")
    en.pack(side=LEFT)
    
    l1 = Label(v, text="Escriba palabras del título:")
    l1.pack(side=LEFT)
    en1 = Entry(v, width=75)
    en1.pack(side=LEFT)
    
    
    b =Button(v, text="Buscar", command=mostrar_lista)
    b.pack(side=LEFT)  
  
def ventana_principal():
    def listar_todo():
        ix=open_dir(dirindex)
        with ix.searcher() as searcher:
            results = searcher.search(query.Every(),limit=None)
            listar_recetas(results)
          
    root = Tk()
    root.geometry("150x100")

    menubar = Menu(root)
    
    datosmenu = Menu(menubar, tearoff=0)
    datosmenu.add_command(label="Cargar", command=cargar)
    datosmenu.add_command(label="Listar", command=listar_todo)
    datosmenu.add_separator()   
    datosmenu.add_command(label="Salir", command=root.quit)
    
    menubar.add_cascade(label="Datos", menu=datosmenu)
    
    buscarmenu = Menu(menubar, tearoff=0)
    buscarmenu.add_command(label="Título o Introducción", command=buscar_titulo_o_introduccion)
    buscarmenu.add_command(label="Fecha", command=busca_rango_fechas)
    buscarmenu.add_command(label="Caracteristicas y Título", command=buscar_caracteristicas_y_titulo)
    
    menubar.add_cascade(label="Buscar", menu=buscarmenu)
        
    root.config(menu=menubar)
    root.mainloop()

                 
            
if __name__ == '__main__':
    ventana_principal()   