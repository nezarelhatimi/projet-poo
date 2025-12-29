import sqlite3

def connect_db():
    return sqlite3.connect("bibliotheque.db")

def create_tables():
    conn = connect_db()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS livres (
        id_livre INTEGER PRIMARY KEY AUTOINCREMENT,
        titre TEXT,
        auteur TEXT,
        disponible INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS etudiants (
        id_etudiant INTEGER PRIMARY KEY AUTOINCREMENT,
        nom TEXT,
        filiere TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS emprunts (
        id_emprunt INTEGER PRIMARY KEY AUTOINCREMENT,
        id_livre INTEGER,
        id_etudiant INTEGER,
        date_emprunt TEXT
    )
    """)

    conn.commit()
    conn.close()
