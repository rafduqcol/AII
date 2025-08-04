      #encoding:latin-1
import os
import shutil
from datetime import datetime
from whoosh.index import create_in,open_dir
from whoosh.fields import Schema, TEXT, KEYWORD, DATETIME, ID
from whoosh.qparser import QueryParser, MultifieldParser
from whoosh import qparser, query
from tkinter import *
from tkinter import messagebox

agenda={}
dirdocs="Ejercicio_1\Docs\Correos"
dirindex="Ejercicio_1\Index"
dirage="Ejercicio_1\Docs\Agenda"

def cargar():
    respuesta = messagebox.askyesno(title="Confirmar",message="Esta seguro que quiere recargar los datos. \nEsta operacion puede ser lenta")
    if respuesta:
        crear_index()
        
def crear_index():
    sch = Schema(remitente = TEXT(stored = True), destinatarios = TEXT(stored = True), 
                 asunto = TEXT(stored = True), fecha = DATETIME(stored = True), 
                 contenido = TEXT(stored = True, phrase=False))
    
    if os.path.exists(dirindex):
        shutil.rmtree(dirindex)
    os.mkdir(dirindex)
    
    ix = create_in(dirindex, schema = sch)
    writer = ix.writer()
    for file in os.listdir(dirdocs):
        leer_correos(writer, file)
    writer.commit()
    messagebox.showinfo("Fin", "Índice creado correctamente con " + str(ix.reader().doc_count()) + " correos")

def crea_agenda():
    try:
        fileobj=open(dirage+'\\'+"agenda.txt", "r")
        email=fileobj.readline()
        while email:
            nombre=fileobj.readline()
            agenda[email.strip()]=nombre.strip()
            email=fileobj.readline()
    except:
        messagebox.showerror("ERROR", "No se ha podido crear la agenda. Compruebe que existe el fichero "+dirage+'\\'+"agenda.txt")
     
def leer_correos(writer, file):
    try: 
            f = open(dirdocs + "\\" + file, "r")
            remitente = f.readline().strip()
            destinatarios = f.readline().strip()
            #Fecha en formato YYYYMMDD
            fecha = datetime.strptime(f.readline().strip(), "%Y%m%d")
            asunto = f.readline().strip()
            contenido = f.read()
            f.close()
            writer.add_document(remitente = remitente, destinatarios = destinatarios, 
                                asunto = asunto, fecha = fecha, contenido = contenido)
    except:
        messagebox.showerror("Error","Error al leer los correos")



def listar(results):      
    v = Toplevel()
    sc = Scrollbar(v)
    sc.pack(side=RIGHT, fill=Y)
    lb = Listbox(v, width=150, yscrollcommand=sc.set)
    for row in results:
        s = 'REMITENTE: ' + row['remitente']
        lb.insert(END, s)       
        s = "DESTINATARIOS: " + row['destinatarios']
        lb.insert(END, s)
        s = "FECHA: " + row['fecha'].strftime('%d-%m-%Y')
        lb.insert(END, s)
        s = "ASUNTO: " + row['asunto']
        lb.insert(END, s)
        s = "CUERPO: " + row['contenido']
        lb.insert(END, s)
        lb.insert(END,"------------------------------------------------------------------------\n")
    lb.pack(side=LEFT, fill=BOTH)
    sc.config(command=lb.yview)

#Busca cuerpo o asunto que contengan todas las palabras de la consulta
def buscar_asunto_o_cuerpo():
    def listar_asunto_o_cuerpo(event):
        ix = open_dir(dirindex)
        with ix.searcher() as searcher:
            query = MultifieldParser(["asunto", "contenido"], ix.schema).parse(entry.get())
            results = searcher.search(query, limit = None)
            listar(results)
    v = Toplevel()
    label = Label(v, text="Introduzca consulta sobre asunto o cuerpo: ")
    label.pack(side=LEFT)
    entry = Entry(v)
    entry.bind("<Return>", listar_asunto_o_cuerpo)
    entry.pack(side=LEFT)

#Busca posteriores a una fecha
def buscar_posteriores_a_fecha():
    def listar_posteriores_a_fecha(event):
        myquery='{'+ str(entry.get()) + ' TO]'
        ix = open_dir(dirindex)
        with ix.searcher() as searcher:
            query = QueryParser("fecha", ix.schema).parse(myquery)
            results = searcher.search(query, limit = None)
            listar(results)
    v = Toplevel()
    label = Label(v, text="Introduzca la fecha (AAAAMMDD): ")
    label.pack(side=LEFT)
    entry = Entry(v)
    entry.bind("<Return>", listar_posteriores_a_fecha)
    entry.pack(side=LEFT)

#Busca en contenido si contiene alguna de las palabras de la consulta
def buscar_spam():
    def listar_spam(event):
        ix = open_dir(dirindex)
        with ix.searcher() as searcher:
            query = QueryParser("contenido", ix.schema,group=qparser.OrGroup).parse(str(entry.get()))
            results = searcher.search(query, limit = None)
            listar(results)
    v = Toplevel()
    label = Label(v, text="Buscando spam")
    label.pack(side=LEFT)
    entry = Entry(v)
    entry.bind("<Return>", listar_spam)
    entry.pack(side=LEFT)


def ventana_principal():
    def listar_todo():
        ix=open_dir(dirindex)
        with ix.searcher() as searcher:
            results = searcher.search(query.Every(),limit=None)
            listar(results) 
    
    raiz = Tk()

    menu = Menu(raiz)

    #DATOS
    menudatos = Menu(menu, tearoff=0)
    menudatos.add_command(label="Cargar", command=cargar)
    menudatos.add_command(label="Listar", command=listar_todo)
    menudatos.add_command(label="Salir", command=raiz.quit)
    menu.add_cascade(label="Datos", menu=menudatos)

    #BUSCAR
    menubuscar = Menu(menu, tearoff=0)
    menubuscar.add_command(label="Asunto o Cuerpo", command=buscar_asunto_o_cuerpo)
    menubuscar.add_command(label="Posteriores a una Fecha", command=buscar_posteriores_a_fecha)
    menubuscar.add_command(label="Spam", command=buscar_spam)
    menu.add_cascade(label="Buscar", menu=menubuscar)

    raiz.config(menu=menu)

    raiz.mainloop()           
    
if __name__ == "__main__":
    ventana_principal()