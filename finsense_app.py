import os
import requests
import pandas as pd
import altair as alt
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

API = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="FinSense", layout="wide")

# ---------- Sidebar ----------
st.sidebar.title("FinSense")
user_id = st.sidebar.text_input("User ID", value="adam001")

year = st.sidebar.number_input("Année", min_value=2000, max_value=2100, value=2025, step=1)
month = st.sidebar.number_input("Mois", min_value=1, max_value=12, value=12, step=1)

# ---------- Tabs ----------
tabs = st.tabs(["📝 Saisie (Paragraphe)", "🎯 Objectifs", "📊 Dashboard", "💡 Conseils IA"])

# ---------- Helpers ----------
def api_get(path: str, params=None):
    url = f"{API}{path}"
    r = requests.get(url, params=params, timeout=15)
    return r

def api_post(path: str, json=None):
    url = f"{API}{path}"
    r = requests.post(url, json=json, timeout=15)
    return r

# ---------- Tab 1: Paragraph ----------
with tabs[0]:
    st.header("📝 Ajouter vos dépenses (paragraphe)")
    st.caption("Ex: J’ai dépensé 120 DH transport, 85 DH chez McDo, 300 DH courses, 150 DH internet...")

    text = st.text_area("Votre paragraphe", height=150)

    c1, c2 = st.columns([1, 2])
    with c1:
        if st.button("Analyser & enregistrer", use_container_width=True):
            if not text.strip():
                st.warning("Veuillez saisir un paragraphe.")
            else:
                payload = {"user_id": user_id, "year": int(year), "month": int(month), "text": text}
                try:
                    r = api_post("/parse", json=payload)
                    if r.status_code != 200:
                        st.error(f"Erreur API: {r.status_code} - {r.text}")
                    else:
                        data = r.json()
                        saved = data.get("saved", [])
                        if saved:
                            st.success(f"{len(saved)} dépense(s) enregistrée(s).")
                            st.dataframe(pd.DataFrame(saved), use_container_width=True)
                        else:
                            st.info(data.get("message", "Aucune dépense détectée."))
                except Exception as e:
                    st.error(f"Erreur connexion API: {e}")

    with c2:
        if st.button("Voir résumé du mois", use_container_width=True):
            try:
                rs = api_get(f"/summary/{user_id}/{int(year)}/{int(month)}")
                if rs.status_code != 200:
                    st.error(f"Erreur summary: {rs.status_code} - {rs.text}")
                else:
                    st.json(rs.json())
            except Exception as e:
                st.error(f"Erreur connexion API: {e}")

    st.info("Astuce: ajoutez plusieurs dépenses dans une seule phrase, séparées par virgules.")

st.divider()
st.subheader("🔄 Réinitialisation du mois")

confirm_reset = st.checkbox(
    f"Je confirme la suppression de toutes les données pour {month}/{year}",
    value=False
)

if st.button("RESET TOUT LE MOIS", type="secondary", use_container_width=True):
    if not confirm_reset:
        st.warning("Veuillez confirmer la réinitialisation.")
    else:
        try:
            r = requests.delete(f"{API}/reset/{user_id}/{int(year)}/{int(month)}", timeout=15)
            if r.status_code != 200:
                st.error(f"Erreur reset: {r.status_code} - {r.text}")
            else:
                st.success("✅ Données supprimées. Vous pouvez recommencer depuis zéro.")
                st.rerun()

        except Exception as e:
            st.error(f"Erreur connexion API: {e}")


# ---------- Tab 2: Goals ----------
with tabs[1]:
    st.header("🎯 Objectifs du mois")
    st.caption("Définissez des limites par catégorie (food, transport, shopping, rent, etc.).")

    colA, colB, colC, colD = st.columns([1.2, 1.2, 1, 1])
    with colA:
        category = st.selectbox("Catégorie", ["food","transport","shopping","rent","internet","utilities","health","entertainment","education","subscription","other"])
    with colB:
        monthly_limit = st.number_input("Limite mensuelle (DH)", min_value=1.0, value=1500.0, step=50.0)
    with colC:
        gy = st.number_input("Année objectif", min_value=2000, max_value=2100, value=int(year), step=1)
    with colD:
        gm = st.number_input("Mois objectif", min_value=1, max_value=12, value=int(month), step=1)

    if st.button("Enregistrer l’objectif", use_container_width=True):
        try:
            r = api_post("/goals", json={
                "user_id": user_id,
                "category": category,
                "monthly_limit": float(monthly_limit),
                "year": int(gy),
                "month": int(gm)
            })
            if r.status_code != 200:
                st.error(f"Erreur goals: {r.status_code} - {r.text}")
            else:
                st.success("Objectif enregistré.")
        except Exception as e:
            st.error(f"Erreur connexion API: {e}")

    st.divider()

    # List goals
    try:
        rg = api_get(f"/goals/{user_id}/{int(year)}/{int(month)}")
        if rg.status_code != 200:
            st.error("Impossible de charger les objectifs.")
        else:
            goals = rg.json().get("goals", [])
            if goals:
                st.subheader("Objectifs existants")
                st.dataframe(pd.DataFrame(goals), use_container_width=True)
            else:
                st.info("Aucun objectif pour ce mois.")
    except Exception as e:
        st.error(f"Erreur connexion API: {e}")

# ---------- Tab 3: Dashboard ----------
with tabs[2]:
    st.header("📊 Dashboard")

    try:
        rs = api_get(f"/summary/{user_id}/{int(year)}/{int(month)}")
        if rs.status_code != 200:
            st.error(f"Erreur summary: {rs.status_code} - {rs.text}")
        else:
            summary = rs.json()
            st.metric("Total dépensé (DH)", f"{summary['total_spent']:.2f}")
            st.metric("Nombre de transactions", summary["nb_transactions"])

            # By category chart
            by_cat = summary.get("by_category", {})
            if by_cat:
                df_cat = pd.DataFrame([{"category": k, "total": v} for k, v in by_cat.items()])
                chart_cat = alt.Chart(df_cat).mark_bar().encode(
                    x=alt.X("category:N", sort="-y"),
                    y="total:Q",
                    tooltip=["category", "total"]
                ).properties(height=300)
                st.subheader("Dépenses par catégorie")
                st.altair_chart(chart_cat, use_container_width=True)
            else:
                st.info("Aucune dépense enregistrée pour ce mois.")

            # Daily chart
            daily = summary.get("daily", [])
            if daily:
                df_day = pd.DataFrame(daily)
                df_day["day"] = df_day["day"].astype(int)
                chart_day = alt.Chart(df_day).mark_line(point=True).encode(
                    x=alt.X("day:O", title="Jour"),
                    y=alt.Y("total:Q", title="Total (DH)"),
                    tooltip=["day", "total"]
                ).properties(height=300)
                st.subheader("Évolution quotidienne")
                st.altair_chart(chart_day, use_container_width=True)

            # Transactions table
            rt = api_get(f"/transactions/{user_id}/{int(year)}/{int(month)}")
            txs = rt.json().get("transactions", []) if rt.status_code == 200 else []
            if txs:
                st.subheader("Transactions")
                st.dataframe(pd.DataFrame(txs), use_container_width=True)

    except Exception as e:
        st.error(f"Erreur connexion API: {e}")

# ---------- Tab 4: Advice ----------
with tabs[3]:
    st.header("💡 Conseils financiers intelligents (AI)")
    objective = st.text_input("Objectif personnel (optionnel)", value="Je veux économiser 30% et réduire les dépenses food & shopping.")

    if st.button("Générer les conseils financiers", use_container_width=True):
        try:
            ra = api_get(f"/advice/{user_id}/{int(year)}/{int(month)}", params={"objective": objective})
            if ra.status_code != 200:
                st.error(f"Erreur advice: {ra.status_code} - {ra.text}")
            else:
                advice = ra.json().get("advice", "")
                st.success("Conseils générés.")
                st.text_area("Résultat", value=advice, height=250)
        except Exception as e:
            st.error(f"Erreur connexion API: {e}")

    st.caption("Note: les conseils fonctionnent en mode local (stable). Vous pouvez connecter un LLM plus tard si vous voulez.")
