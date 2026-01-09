from database import get_connection, hash_password

def register(username, password):
    """Crée un nouveau compte utilisateur"""
    if not username or not password:
        return False, "Tous les champs sont requis"
    
    if len(username) < 3:
        return False, "Le nom d'utilisateur doit contenir au moins 3 caractères"
    
    if len(password) < 4:
        return False, "Le mot de passe doit contenir au moins 4 caractères"
    
    if username.lower() == "admin":
        return False, "Ce nom d'utilisateur est réservé"
    
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        # Hash le mot de passe avant de l'enregistrer
        hashed_password = hash_password(password)
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", 
                      (username, hashed_password))
        conn.commit()
        return True, "Compte créé avec succès"
    except Exception as e:
        return False, "Ce nom d'utilisateur existe déjà"
    finally:
        conn.close()

def login(username, password):
    """Vérifie les identifiants de connexion"""
    if not username or not password:
        return False
    
    conn = get_connection()
    cursor = conn.cursor()
    
    # Hash le mot de passe pour le comparer
    hashed_password = hash_password(password)
    
    cursor.execute("SELECT * FROM users WHERE username=? AND password=?", 
                   (username, hashed_password))
    user = cursor.fetchone()
    conn.close()
    
    return user is not None