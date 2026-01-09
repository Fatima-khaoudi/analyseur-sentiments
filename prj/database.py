import sqlite3
import os

# Chemin de la base de données
DB_PATH = os.path.join(os.path.dirname(__file__), "../data/sentiment.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def enregistrer_texte(username, texte, sentiment):
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO history (username, texte, sentiment) VALUES (?, ?, ?)", (username, texte, sentiment))
    conn.commit()
    conn.close()

def recuperer_stats(username):
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT sentiment, COUNT(*) FROM history WHERE username=? GROUP BY sentiment", (username,))
    data = c.fetchall()
    conn.close()
    return dict(data)

def create_default_admin():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", "admin123"))
        conn.commit()
        print("✅ Compte admin créé : admin / admin123")
    conn.close()
