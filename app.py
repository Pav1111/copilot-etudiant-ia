import os
from dotenv import load_dotenv
import streamlit as st
import openai

# Charger les variables d'environnement (.env)
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")
model = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")  # tu peux mettre gpt-4 si dispo

st.set_page_config(page_title="Copilot Étudiant IA", page_icon="🎓", layout="wide")
st.title("Copilot Étudiant IA")
st.caption("Chat, résumé, explication simple et quiz – colle ton cours et travaille plus vite.")

with st.sidebar:
    st.subheader("Paramètres")
    temperature = st.slider("Créativité (temperature)", 0.0, 1.0, 0.2, 0.05)
    max_tokens = st.slider("Max tokens", 256, 4096, 1024, 64)
    base_prompt = st.text_area(
        "Rôle système",
        value=(
            "Tu es un tuteur pédagogue pour un étudiant en cybersécurité/IA. "
            "Tu expliques avec des exemples concrets et des étapes claires."
        ),
        height=120,
    )

tabs = st.tabs(["💬 Chat", "📝 Résumé", "🔍 Expliquer simplement", "❓ Générer un quiz"])

# Mémo global de texte source
st.markdown("### Texte source (facultatif)")
source_text = st.text_area("Colle ici ton cours/article/notes (utilisé par Résumé/Expliquer/Quiz).", height=200)

def chat_completion(messages):
    resp = openai.ChatCompletion.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens
    )
    return resp.choices[0].message["content"]

# ------------------ TAB 1: Chat ------------------
with tabs[0]:
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {"role": "system", "content": base_prompt}
        ]

    for m in st.session_state.chat_history[1:]:
        if m["role"] == "user":
            st.chat_message("user").markdown(m["content"])
        elif m["role"] == "assistant":
            st.chat_message("assistant").markdown(m["content"])

    user_msg = st.chat_input("Pose ta question...")
    if user_msg:
        st.session_state.chat_history.append({"role": "user", "content": user_msg})
        with st.chat_message("assistant"):
            answer = chat_completion(st.session_state.chat_history)
            st.markdown(answer)
        st.session_state.chat_history.append({"role": "assistant", "content": answer})

    if st.button("🧹 Réinitialiser la conversation"):
        st.session_state.chat_history = [{"role": "system", "content": base_prompt}]
        st.rerun()

# ------------------ TAB 2: Résumé ------------------
with tabs[1]:
    st.subheader("Résumer un texte")
    goal = st.selectbox("Style de résumé", ["Bullet points", "Plan structuré", "TL;DR (3–5 lignes)"])
    if st.button("Résumer"):
        if not source_text.strip():
            st.warning("Colle d’abord un texte source.")
        else:
            style = {
                "Bullet points": "en puces synthétiques avec lignes courtes",
                "Plan structuré": "en sections I/II/III avec sous-points",
                "TL;DR (3–5 lignes)": "en 3 à 5 lignes très concises"
            }[goal]
            prompt = (
                f"Résumé {style}. Garde les notions, définitions, formules et étapes clés.\n\n"
                f"Texte à résumer:\n{source_text}"
            )
            out = chat_completion([
                {"role": "system", "content": base_prompt},
                {"role": "user", "content": prompt},
            ])
            st.markdown(out)

# ------------------ TAB 3: Expliquer simplement ------------------
with tabs[2]:
    st.subheader("Expliquer comme si j'avais 12 ans")
    focus = st.text_input("Concept à expliquer (ex: RAG, chiffrement RSA, overfitting) :")
    if st.button("Expliquer"):
        if not (source_text.strip() or focus.strip()):
            st.warning("Ajoute un concept ou un texte source.")
        else:
            prompt = (
                "Explique simplement, avec analogies concrètes et un mini-exercice d’application. "
                "Évite le jargon, ou alors définis-le.\n\n"
                f"Concept: {focus or 'extraits du texte'}\n\n"
                f"Texte (si utile):\n{source_text}"
            )
            out = chat_completion([
                {"role": "system", "content": base_prompt},
                {"role": "user", "content": prompt},
            ])
            st.markdown(out)

# ------------------ TAB 4: Quiz ------------------
with tabs[3]:
    st.subheader("Générer un quiz (QCM)")
    nb = st.slider("Nombre de questions", 3, 20, 8, 1)
    if st.button("Générer le QCM"):
        if not source_text.strip():
            st.warning("Colle d’abord un texte source.")
        else:
            prompt = (
                f"Génère un QCM de {nb} questions sur le texte ci-dessous. "
                "Pour chaque question: 1 bonne réponse + 3 distracteurs plausibles. "
                "Indique la solution à la fin, dans une section séparée.\n\n"
                f"Texte:\n{source_text}"
            )
            out = chat_completion([
                {"role": "system", "content": base_prompt},
                {"role": "user", "content": prompt},
            ])
            st.markdown(out)
