import streamlit as st
from auth import login, register
from sentiment_model import analyser_sentiment
from database import enregistrer_texte, recuperer_stats, get_connection, create_default_admin
import matplotlib.pyplot as plt
import pandas as pd

st.set_page_config(page_title="Analyseur de Sentiments", layout="wide")

# ===== SESSION =====
if "logged" not in st.session_state:
    st.session_state.logged = False
if "username" not in st.session_state:
    st.session_state.username = ""

# Créer admin par défaut si besoin
create_default_admin()

# ===== PAGE LOGIN =====
def page_login():
    st.title("🔐 Connexion")

    username = st.text_input("Nom d'utilisateur")
    password = st.text_input("Mot de passe", type="password")

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Se connecter"):
            if login(username, password):
                st.session_state.logged = True
                st.session_state.username = username
                st.success(f"✅ Bienvenue {username}")
                st.rerun()
            else:
                st.error("❌ Identifiants incorrects")

    with col2:
        if username != "admin":  # admin ne s'inscrit pas
            if st.button("Créer un compte"):
                if register(username, password):
                    st.success("🎉 Compte créé !")
                else:
                    st.error("⚠️ Nom d'utilisateur déjà utilisé")

# ===== PAGE ANALYSE =====
def page_analyse():
    st.header("📝 Analyse de texte")
    texte = st.text_area("Entrez votre texte :", height=150)
    if st.button("Analyser"):
        if texte.strip():
            resultat = analyser_sentiment(texte)
            enregistrer_texte(st.session_state.username, texte, resultat)

            couleur = {"Positif": "green", "Négatif": "red", "Neutre": "gray"}[resultat]
            emoji = {"Positif": "✅", "Négatif": "❌", "Neutre": "⚪"}[resultat]

            st.markdown(f"<h2 style='color:{couleur}'>{emoji} {resultat}</h2>", unsafe_allow_html=True)
        else:
            st.warning("⚠️ Entrez un texte")
def telecharger_historique(username=None):
    """Télécharger l'historique en CSV"""
    conn = get_connection()
    c = conn.cursor()
    
    if username and username != "admin":
        # Historique d’un utilisateur spécifique
        c.execute("SELECT username, texte, sentiment, date FROM history WHERE username=? ORDER BY date DESC", (username,))
    else:
        # Historique complet (admin)
        c.execute("SELECT username, texte, sentiment, date FROM history ORDER BY date DESC")
    
    rows = c.fetchall()
    conn.close()

    if not rows:
        st.info("Aucune donnée à télécharger")
        return

    # Convertir en DataFrame pandas
    df = pd.DataFrame(rows, columns=["Utilisateur", "Texte", "Sentiment", "Date"])
    
    # Bouton pour télécharger le CSV
    st.download_button(
        label="📥 Télécharger l'historique",
        data=df.to_csv(index=False).encode('utf-8'),
        file_name="historique.csv",
        mime="text/csv"
    )

# ===== HISTORIQUE USER =====
def page_historique():
    st.header("📚 Votre historique")
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT texte, sentiment, date FROM history WHERE username=? ORDER BY date DESC",
        (st.session_state.username,)
    )
    rows = c.fetchall()
    conn.close()

    if rows:
        for t, s, d in rows:
            st.markdown(f"**Texte :** {t}")
            st.markdown(f"**Sentiment :** {s}")
            st.markdown(f"**Date :** {d}")
            st.divider()
        
        # 🔹 Ajouter le bouton de téléchargement pour cet utilisateur
        telecharger_historique(st.session_state.username)
    else:
        st.info("Aucune analyse")


# ===== STATS USER =====
def page_stats():
    st.header("📊 Vos statistiques")
    stats = recuperer_stats(st.session_state.username)
    if stats:
        fig, ax = plt.subplots()
        ax.pie(stats.values(), labels=stats.keys(), autopct="%1.1f%%")
        st.pyplot(fig)
    else:
        st.info("Pas de statistiques")

# ===== PAGE ADMIN =====
def page_admin():
    st.header("👑 Administration – Historique global")
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT username, texte, sentiment, date FROM history ORDER BY date DESC")
    rows = c.fetchall()
    conn.close()

    if rows:
        for u, t, s, d in rows:
            st.markdown(f"👤 **{u}**")
            st.markdown(f"📝 {t}")
            st.markdown(f"📌 {s} | 🕒 {d}")
            st.divider()
        
        # 🔹 Ajouter le bouton de téléchargement pour l’admin
        telecharger_historique()
    else:
        st.info("Aucune donnée")

# ===== ROUTAGE =====
if not st.session_state.logged:
    page_login()
else:
    menu = ["Analyse", "Historique", "Statistiques"]
    if st.session_state.username == "admin":
        menu.append("Admin")
    menu.append("Déconnexion")

    choix = st.sidebar.radio("Navigation", menu)

    if choix == "Analyse":
        page_analyse()
    elif choix == "Historique":
        page_historique()
    elif choix == "Statistiques":
        page_stats()
    elif choix == "Admin":
        page_admin()
    elif choix == "Déconnexion":
        st.session_state.logged = False
        st.session_state.username = ""
        st.rerun()

