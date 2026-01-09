import streamlit as st
from auth import login, register
from sentiment_model import analyser_sentiment
from database import (enregistrer_texte, recuperer_stats, recuperer_historique,
                     recuperer_tout_historique, create_default_admin)
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Configuration
st.set_page_config(
    page_title="Analyseur de Sentiments",
    page_icon="🎭",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS MODERNE - INSPIRÉ GITHUB
st.markdown("""
<style>
    /* Fond principal */
    .stApp {
        background: linear-gradient(135deg, #0d1117 0%, #161b22 100%);
    }
    
    /* Cache header/footer Streamlit */
    header {visibility: hidden;}
    footer {visibility: hidden;}
    #MainMenu {visibility: hidden;}
    
    /* Sidebar moderne */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1117 0%, #161b22 100%);
        border-right: 1px solid #30363d;
    }
    
    [data-testid="stSidebar"] * {
        color: #c9d1d9 !important;
    }
    
    /* Titres */
    h1, h2, h3 {
        color: #c9d1d9 !important;
        font-weight: 600;
    }
    
    /* Carte de login */
    .login-container {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 2.5rem;
        box-shadow: 0 8px 24px rgba(0,0,0,0.4);
        max-width: 400px;
        margin: 3rem auto;
    }
    
    .login-title {
        font-size: 2rem;
        font-weight: 600;
        color: #c9d1d9;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    
    /* Inputs modernes */
    .stTextInput > div > div > input {
        background: #0d1117;
        border: 1px solid #30363d;
        border-radius: 6px;
        padding: 0.75rem;
        color: #c9d1d9;
        font-size: 1rem;
        transition: all 0.2s;
    }
    
    .stTextInput > div > div > input:focus {
        border-color: #58a6ff;
        box-shadow: 0 0 0 3px rgba(88, 166, 255, 0.3);
        background: #0d1117;
    }
    
    .stTextInput > label {
        color: #8b949e !important;
        font-weight: 500;
        font-size: 0.95rem;
    }
    
    /* TextArea */
    .stTextArea > div > div > textarea {
        background: #0d1117;
        border: 1px solid #30363d;
        border-radius: 6px;
        padding: 0.75rem;
        color: #c9d1d9;
        font-size: 1rem;
    }
    
    .stTextArea > div > div > textarea:focus {
        border-color: #58a6ff;
        box-shadow: 0 0 0 3px rgba(88, 166, 255, 0.3);
    }
    
    /* Boutons style GitHub */
    .stButton > button {
        background: #238636;
        color: white;
        border: 1px solid rgba(27,31,36,0.15);
        border-radius: 6px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        font-size: 1rem;
        transition: all 0.2s;
        box-shadow: 0 1px 0 rgba(27,31,36,0.04);
    }
    
    .stButton > button:hover {
        background: #2ea043;
        box-shadow: 0 1px 0 rgba(27,31,36,0.1), inset 0 1px 0 rgba(255,255,255,0.03);
        transform: translateY(-1px);
    }
    
    .stButton > button:active {
        background: #238636;
        box-shadow: inset 0 0.15em 0.3em rgba(27,31,36,0.15);
    }
    
    /* Bouton secondaire */
    .stButton > button[kind="secondary"] {
        background: #21262d;
        color: #c9d1d9;
        border: 1px solid #30363d;
    }
    
    .stButton > button[kind="secondary"]:hover {
        background: #30363d;
        border-color: #8b949e;
    }
    
    /* Radio buttons sidebar */
    .stRadio > div {
        background: transparent;
    }
    
    .stRadio > div > label {
        background: #21262d;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        margin: 0.25rem 0;
        border: 1px solid #30363d;
        transition: all 0.2s;
    }
    
    .stRadio > div > label:hover {
        background: #30363d;
        border-color: #58a6ff;
    }
    
    .stRadio > div > label[data-baseweb="radio"] > div:first-child {
        background: #238636;
    }
    
    /* Messages */
    .stSuccess {
        background: rgba(35, 134, 54, 0.15);
        border: 1px solid #2ea043;
        border-radius: 6px;
        color: #3fb950;
    }
    
    .stError {
        background: rgba(248, 81, 73, 0.15);
        border: 1px solid #f85149;
        border-radius: 6px;
        color: #f85149;
    }
    
    .stWarning {
        background: rgba(187, 128, 9, 0.15);
        border: 1px solid #d29922;
        border-radius: 6px;
        color: #f0b72f;
    }
    
    .stInfo {
        background: rgba(88, 166, 255, 0.15);
        border: 1px solid #58a6ff;
        border-radius: 6px;
        color: #79c0ff;
    }
    
    /* Métriques */
    [data-testid="stMetricValue"] {
        color: #c9d1d9;
        font-size: 2rem;
        font-weight: 600;
    }
    
    [data-testid="stMetricLabel"] {
        color: #8b949e;
    }
    
    /* Cartes */
    .card {
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
        transition: all 0.2s;
    }
    
    .card:hover {
        border-color: #58a6ff;
        box-shadow: 0 4px 12px rgba(88, 166, 255, 0.2);
    }
    
    /* Divider */
    hr {
        border-color: #30363d;
    }
    
    /* Download button */
    .stDownloadButton > button {
        background: #21262d;
        color: #58a6ff;
        border: 1px solid #30363d;
    }
    
    .stDownloadButton > button:hover {
        background: #30363d;
        border-color: #58a6ff;
    }
    
    /* Animations */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .main > div {
        animation: fadeIn 0.3s ease-out;
    }
</style>
""", unsafe_allow_html=True)

# Initialisation
create_default_admin()

if "logged" not in st.session_state:
    st.session_state.logged = False
if "username" not in st.session_state:
    st.session_state.username = ""

# ========== PAGE LOGIN ==========
def page_login():
    col1, col2, col3 = st.columns([1, 1.5, 1])
    
    with col2:
        st.markdown("<div class='login-container'>", unsafe_allow_html=True)
        st.markdown("<h1 class='login-title'>🎭 Analyseur de Sentiments</h1>", unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["Connexion", "Inscription"])
        
        # CONNEXION
        with tab1:
            with st.form("login_form"):
                username = st.text_input("Nom d'utilisateur", placeholder="Entrez votre nom d'utilisateur")
                password = st.text_input("Mot de passe", type="password", placeholder="Entrez votre mot de passe")
                
                submitted = st.form_submit_button("Se connecter", use_container_width=True)
                
                if submitted:
                    if login(username, password):
                        st.session_state.logged = True
                        st.session_state.username = username
                        st.success(f"✅ Bienvenue {username}")
                        st.rerun()
                    else:
                        st.error("❌ Identifiants incorrects")
        
        # INSCRIPTION
        with tab2:
            with st.form("register_form"):
                new_username = st.text_input("Nom d'utilisateur", placeholder="Choisissez un nom (min. 3 caractères)", key="reg_user")
                new_password = st.text_input("Mot de passe", type="password", placeholder="Choisissez un mot de passe (min. 4 caractères)", key="reg_pass")
                confirm_password = st.text_input("Confirmer", type="password", placeholder="Confirmez votre mot de passe", key="reg_confirm")
                
                submitted = st.form_submit_button("Créer un compte", use_container_width=True)
                
                if submitted:
                    if new_password != confirm_password:
                        st.error("❌ Les mots de passe ne correspondent pas")
                    else:
                        success, message = register(new_username, new_password)
                        if success:
                            st.success(f"🎉 {message}")
                        else:
                            st.error(f"❌ {message}")
        
        st.markdown("</div>", unsafe_allow_html=True)

# ========== PAGE ANALYSE ==========
def page_analyse():
    st.title("📝 Analyse de Sentiment")
    st.markdown("Découvrez le sentiment émotionnel de vos textes")
    
    texte = st.text_area("Entrez votre texte :", height=150, placeholder="Exemple : Je suis très heureux de travailler sur ce projet !")
    
    if st.button("🔍 Analyser", type="primary"):
        if texte.strip():
            with st.spinner("Analyse en cours..."):
                resultat = analyser_sentiment(texte)
                enregistrer_texte(st.session_state.username, texte, resultat)
                
                # Affichage moderne
                col1, col2, col3 = st.columns(3)
                
                emoji_map = {"Positif": "😊", "Négatif": "😞", "Neutre": "😐"}
                color_map = {"Positif": "#3fb950", "Négatif": "#f85149", "Neutre": "#8b949e"}
                
                with col2:
                    st.markdown(f"""
                    <div style='text-align: center; padding: 2rem; background: #161b22; border-radius: 12px; border: 2px solid {color_map[resultat]};'>
                        <div style='font-size: 4rem; margin-bottom: 0.5rem;'>{emoji_map[resultat]}</div>
                        <div style='font-size: 2rem; font-weight: 600; color: {color_map[resultat]};'>{resultat}</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.success("✅ Analyse sauvegardée dans votre historique !")
        else:
            st.warning("⚠️ Veuillez entrer un texte à analyser")

# ========== HISTORIQUE ==========
def page_historique():
    st.title("📚 Historique des Analyses")
    
    rows = recuperer_historique(st.session_state.username)
    
    if rows:
        st.info(f"📊 Vous avez effectué **{len(rows)}** analyses")
        
        for texte, sentiment, date in rows:
            emoji = {"Positif": "😊", "Négatif": "😞", "Neutre": "😐"}[sentiment]
            color = {"Positif": "#3fb950", "Négatif": "#f85149", "Neutre": "#8b949e"}[sentiment]
            
            st.markdown(f"""
            <div class='card'>
                <div style='color: {color}; font-weight: 600; margin-bottom: 0.5rem;'>
                    {emoji} {sentiment}
                </div>
                <div style='color: #c9d1d9; margin-bottom: 0.5rem;'>{texte}</div>
                <div style='color: #8b949e; font-size: 0.85rem;'>🕒 {date}</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Export CSV
        df = pd.DataFrame(rows, columns=["Texte", "Sentiment", "Date"])
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Télécharger en CSV", csv, "historique.csv", "text/csv")
    else:
        st.info("📭 Aucune analyse pour le moment")

# ========== STATISTIQUES ==========
def page_stats():
    st.title("📈 Statistiques")
    
    stats = recuperer_stats(st.session_state.username)
    
    if stats:
        # Métriques
        col1, col2, col3 = st.columns(3)
        total = sum(stats.values())
        
        with col1:
            st.metric("😊 Positifs", stats.get("Positif", 0))
        with col2:
            st.metric("😞 Négatifs", stats.get("Négatif", 0))
        with col3:
            st.metric("😐 Neutres", stats.get("Neutre", 0))
        
        st.markdown(f"<div style='text-align: center; color: #8b949e; margin: 1rem 0;'>Total : {total} analyses</div>", unsafe_allow_html=True)
        
        # Graphique Plotly moderne
        fig = px.pie(
            values=list(stats.values()),
            names=list(stats.keys()),
            title="Répartition des Sentiments",
            color_discrete_map={"Positif": "#3fb950", "Négatif": "#f85149", "Neutre": "#8b949e"},
            hole=0.4
        )
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#c9d1d9', size=14)
        )
        
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("📊 Pas encore de statistiques. Analysez des textes pour voir vos stats !")

# ========== ADMIN ==========
def page_admin():
    st.title("👑 Administration")
    
    rows = recuperer_tout_historique()
    
    if rows:
        st.info(f"📊 Total : **{len(rows)}** analyses")
        
        for username, texte, sentiment, date in rows:
            emoji = {"Positif": "😊", "Négatif": "😞", "Neutre": "😐"}[sentiment]
            color = {"Positif": "#3fb950", "Négatif": "#f85149", "Neutre": "#8b949e"}[sentiment]
            
            st.markdown(f"""
            <div class='card'>
                <div style='color: #58a6ff; font-weight: 600; margin-bottom: 0.5rem;'>
                    👤 {username}
                </div>
                <div style='color: {color}; font-weight: 600; margin-bottom: 0.5rem;'>
                    {emoji} {sentiment}
                </div>
                <div style='color: #c9d1d9; margin-bottom: 0.5rem;'>{texte}</div>
                <div style='color: #8b949e; font-size: 0.85rem;'>🕒 {date}</div>
            </div>
            """, unsafe_allow_html=True)
        
        # Export CSV global
        df = pd.DataFrame(rows, columns=["Utilisateur", "Texte", "Sentiment", "Date"])
        csv = df.to_csv(index=False).encode('utf-8')
        st.download_button("📥 Télécharger tout", csv, "historique_complet.csv", "text/csv")
    else:
        st.info("📭 Aucune donnée")

# ========== ROUTING ==========
if not st.session_state.logged:
    page_login()
else:
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.username}")
        st.markdown("---")
        
        menu = ["Analyse", "Historique", "Statistiques"]
        if st.session_state.username == "admin":
            menu.append("Admin")
        menu.append("Déconnexion")
        
        choix = st.radio("Navigation", menu, label_visibility="collapsed")
    
    # Pages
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