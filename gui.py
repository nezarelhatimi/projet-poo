import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

Database = "bibliotheque.db"

def creer_tables():
    with sqlite3.connect(Database) as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS livre (
            id_livre INTEGER PRIMARY KEY AUTOINCREMENT,
            titre TEXT NOT NULL,
            auteur TEXT NOT NULL,
            annee INTEGER,
            pages INTEGER
        );
        CREATE TABLE IF NOT EXISTS client (
            id_client INTEGER PRIMARY KEY AUTOINCREMENT,
            nom TEXT NOT NULL
        );
        """)
    # Ajouter la colonne nb_achats si elle n'existe pas
    with sqlite3.connect(Database) as db:
        try:
            db.execute("ALTER TABLE client ADD COLUMN nb_achats INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass

def inser_livre(titre, auteur, annee, pages):
    with sqlite3.connect(Database) as db:
        db.execute(
            "INSERT INTO livre (titre, auteur, annee, pages) VALUES (?, ?, ?, ?)",
            (titre, auteur, annee, pages)
        )

def supprimer_livre(id_livre):
    with sqlite3.connect(Database) as db:
        db.execute("DELETE FROM livre WHERE id_livre=?", (id_livre,))

def inser_client(nom, nb_achats):
    with sqlite3.connect(Database) as db:
        db.execute(
            "INSERT INTO client (nom, nb_achats) VALUES (?, ?)",
            (nom, nb_achats)
        )

def supprimer_client(id_client):
    with sqlite3.connect(Database) as db:
        db.execute("DELETE FROM client WHERE id_client=?", (id_client,))

def get_livres():
    db = sqlite3.connect(Database)
    db.row_factory = sqlite3.Row
    rows = db.execute("SELECT * FROM livre").fetchall()
    db.close()
    return rows

def get_auteurs():
    db = sqlite3.connect(Database)
    db.row_factory = sqlite3.Row
    rows = db.execute(
        "SELECT auteur, COUNT(*) as nb_livres FROM livre GROUP BY auteur"
    ).fetchall()
    db.close()
    return rows

def get_clients():
    db = sqlite3.connect(Database)
    db.row_factory = sqlite3.Row
    rows = db.execute(
        "SELECT id_client, nom, nb_achats FROM client"
    ).fetchall()
    db.close()
    return rows

creer_tables()

FOND = "#f5f5f5"
BTN_BG = "#4a90e2"
BTN_FG = "#ffffff"
FONT_BTN = ("Arial", 12, "bold")
FONT_LABEL = ("Arial", 12)

class App:
    def __init__(self, root):
        self.root = root
        root.title("Gestion Bibliothèque")
        root.geometry("1100x700")
        root.configure(bg=FOND)

        self.top_frame = tk.Frame(root, bg=FOND)
        self.top_frame.pack(side="top", fill="x")

        self.content_frame = tk.Frame(root, bg=FOND)
        self.content_frame.pack(side="top", fill="both", expand=True)

        tk.Button(self.top_frame, text="Livres", width=20, bg=BTN_BG, fg=BTN_FG,
                  font=FONT_BTN, command=self.show_livres).pack(side="left", padx=5, pady=10)
        tk.Button(self.top_frame, text="Auteurs", width=20, bg=BTN_BG, fg=BTN_FG,
                  font=FONT_BTN, command=self.show_auteurs).pack(side="left", padx=5, pady=10)
        tk.Button(self.top_frame, text="Clients", width=20, bg=BTN_BG, fg=BTN_FG,
                  font=FONT_BTN, command=self.show_clients).pack(side="left", padx=5, pady=10)
        tk.Button(self.top_frame, text="Quitter", width=20, bg=BTN_BG, fg=BTN_FG,
                  font=FONT_BTN, command=root.destroy).pack(side="left", padx=5, pady=10)

        self.current_frame = None
        self.show_livres()

    def clear_content(self):
        if self.current_frame:
            self.current_frame.destroy()

    def show_livres(self):
        self.clear_content()
        self.current_frame = tk.Frame(self.content_frame, bg=FOND)
        self.current_frame.pack(fill="both", expand=True, padx=20, pady=20)

        frm = tk.Frame(self.current_frame, bg=FOND)
        frm.pack(fill="x")

        titre = tk.StringVar()
        auteur = tk.StringVar()
        annee = tk.StringVar()
        pages = tk.StringVar()
        sup = tk.StringVar()

        tk.Label(frm, text="Titre", bg=FOND, font=FONT_LABEL).grid(row=0, column=0)
        tk.Entry(frm, textvariable=titre).grid(row=0, column=1)
        tk.Label(frm, text="Auteur", bg=FOND, font=FONT_LABEL).grid(row=0, column=2)
        tk.Entry(frm, textvariable=auteur).grid(row=0, column=3)

        tk.Label(frm, text="Année", bg=FOND, font=FONT_LABEL).grid(row=1, column=0)
        tk.Entry(frm, textvariable=annee).grid(row=1, column=1)
        tk.Label(frm, text="Pages", bg=FOND, font=FONT_LABEL).grid(row=1, column=2)
        tk.Entry(frm, textvariable=pages).grid(row=1, column=3)

        tk.Label(frm, text="ID à supprimer", bg=FOND, font=FONT_LABEL).grid(row=2, column=0)
        tk.Entry(frm, textvariable=sup).grid(row=2, column=1)

        tk.Button(frm, text="Ajouter", bg=BTN_BG, fg=BTN_FG,
                  command=lambda: ajouter()).grid(row=3, column=0, pady=10)
        tk.Button(frm, text="Supprimer", bg=BTN_BG, fg=BTN_FG,
                  command=lambda: supprimer()).grid(row=3, column=1)

        tree = ttk.Treeview(self.current_frame,
                            columns=("ID", "Titre", "Auteur", "Année", "Pages"),
                            show="headings")
        for c in tree["columns"]:
            tree.heading(c, text=c)
        tree.pack(fill="both", expand=True)

        def refresh():
            tree.delete(*tree.get_children())
            for r in get_livres():
                tree.insert("", "end",
                            values=(r["id_livre"], r["titre"], r["auteur"],
                                    r["annee"], r["pages"]))

        def ajouter():
            if not titre.get() or not auteur.get() or not annee.get().isdigit() or not pages.get().isdigit():
                return
            inser_livre(titre.get(), auteur.get(), int(annee.get()), int(pages.get()))
            refresh()

        def supprimer():
            if sup.get().isdigit():
                supprimer_livre(int(sup.get()))
                refresh()

        refresh()

    def show_auteurs(self):
        self.clear_content()
        self.current_frame = tk.Frame(self.content_frame, bg=FOND)
        self.current_frame.pack(fill="both", expand=True)

        tree = ttk.Treeview(self.current_frame,
                            columns=("Auteur", "Nombre de livres"),
                            show="headings")
        for c in tree["columns"]:
            tree.heading(c, text=c)
        tree.pack(fill="both", expand=True)

        for r in get_auteurs():
            tree.insert("", "end", values=(r["auteur"], r["nb_livres"]))

    def show_clients(self):
        self.clear_content()
        self.current_frame = tk.Frame(self.content_frame, bg=FOND)
        self.current_frame.pack(fill="both", expand=True, padx=20, pady=20)

        frm = tk.Frame(self.current_frame, bg=FOND)
        frm.pack(fill="x")

        nom = tk.StringVar()
        nb = tk.StringVar()
        sup = tk.StringVar()

        tk.Label(frm, text="Nom Client", bg=FOND, font=FONT_LABEL).grid(row=0, column=0)
        tk.Entry(frm, textvariable=nom).grid(row=0, column=1)
        tk.Label(frm, text="Nombre d'achats", bg=FOND, font=FONT_LABEL).grid(row=0, column=2)
        tk.Entry(frm, textvariable=nb).grid(row=0, column=3)

        tk.Label(frm, text="ID à supprimer", bg=FOND, font=FONT_LABEL).grid(row=1, column=0)
        tk.Entry(frm, textvariable=sup).grid(row=1, column=1)

        tk.Button(frm, text="Ajouter", bg=BTN_BG, fg=BTN_FG,
                  command=lambda: ajouter()).grid(row=2, column=0, pady=10)
        tk.Button(frm, text="Supprimer", bg=BTN_BG, fg=BTN_FG,
                  command=lambda: supprimer()).grid(row=2, column=1)

        tree = ttk.Treeview(self.current_frame,
                            columns=("ID", "Nom", "Nombre d'achats"),
                            show="headings")
        for c in tree["columns"]:
            tree.heading(c, text=c)
        tree.pack(fill="both", expand=True)

        def refresh():
            tree.delete(*tree.get_children())
            for r in get_clients():
                tree.insert("", "end",
                            values=(r["id_client"], r["nom"], r["nb_achats"]))

        def ajouter():
            if not nom.get() or not nb.get().isdigit():
                return
            inser_client(nom.get(), int(nb.get()))
            refresh()

        def supprimer():
            if sup.get().isdigit():
                supprimer_client(int(sup.get()))
                refresh()

        refresh()

root = tk.Tk()
app = App(root)
root.mainloop()
