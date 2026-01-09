import sqlite3
import os
import hashlib

# Chemin de la base de données
DB_PATH = os.path.join(os.path.dirname(__file__), "../data/sentiment.db")

def get_connection():
    """Connexion à la base de données"""
    return sqlite3.connect(DB_PATH)

def hash_password(password):
    """Hash le mot de passe avec SHA-256 pour la sécurité"""
    return hashlib.sha256(password.encode()).hexdigest()

def create_tables():
    """Crée les tables si elles n'existent pas"""
    conn = get_connection()
    c = conn.cursor()
    
    # Table users
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Table history
    c.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            texte TEXT,
            sentiment TEXT,
            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    conn.commit()
    conn.close()

def create_default_admin():
    """Crée le compte admin par défaut"""
    conn = get_connection()
    c = conn.cursor()
    
    c.execute("SELECT * FROM users WHERE username='admin'")
    if not c.fetchone():
        hashed_password = hash_password("admin123")
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", ("admin", hashed_password))
        conn.commit()
        print("✅ Compte admin créé : admin / admin123")
    
    conn.close()

def enregistrer_texte(username, texte, sentiment):
    """Enregistre une analyse dans l'historique"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("INSERT INTO history (username, texte, sentiment) VALUES (?, ?, ?)", 
              (username, texte, sentiment))
    conn.commit()
    conn.close()

def recuperer_stats(username):
    """Récupère les statistiques d'un utilisateur"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT sentiment, COUNT(*) FROM history WHERE username=? GROUP BY sentiment", 
              (username,))
    data = c.fetchall()
    conn.close()
    return dict(data) if data else None

def recuperer_historique(username):
    """Récupère l'historique d'un utilisateur"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT texte, sentiment, date FROM history WHERE username=? ORDER BY date DESC", 
              (username,))
    rows = c.fetchall()
    conn.close()
    return rows

def recuperer_tout_historique():
    """Récupère tout l'historique (pour admin)"""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT username, texte, sentiment, date FROM history ORDER BY date DESC")
    rows = c.fetchall()
    conn.close()
    return rows

# Initialiser les tables au démarrage
create_tables()