import os
from typing import Dict, List

def _local_advice(summary: Dict, objective: str) -> str:
    total = summary.get("total_spent", 0.0)
    by_cat: Dict[str, float] = summary.get("by_category", {}) or {}
    goals: List[Dict] = summary.get("goals", []) or []

    # Top category
    if by_cat:
        top_cat = max(by_cat, key=lambda k: by_cat[k])
        top_val = by_cat[top_cat]
    else:
        top_cat = "other"
        top_val = 0.0

    lines = []
    lines.append(f"Résumé: vous avez dépensé {total:.2f} DH ce mois-ci.")
    lines.append(f"Catégorie principale: {top_cat} ({top_val:.2f} DH).")

    # Goal checks
    if goals:
        lines.append("Analyse des objectifs:")
        for g in goals:
            cat = g["category"]
            limit_ = float(g["monthly_limit"])
            spent = float(by_cat.get(cat, 0.0))
            if spent > limit_:
                over = spent - limit_
                lines.append(f"- {cat}: {spent:.2f} / {limit_:.2f} DH → Dépassement de {over:.2f} DH. Réduisez de {over:.2f} DH.")
            else:
                left = limit_ - spent
                lines.append(f"- {cat}: {spent:.2f} / {limit_:.2f} DH → OK. Il reste {left:.2f} DH.")
    else:
        lines.append("Aucun objectif défini. Ajoutez des limites par catégorie pour un meilleur suivi.")

    # Objective text
    if objective.strip():
        lines.append(f"Objectif personnel: {objective.strip()}")

    # Actionable suggestions
    lines.append("Actions rapides (conseils):")
    if top_cat in ("food", "shopping", "entertainment"):
        lines.append(f"- Fixez un plafond hebdomadaire sur '{top_cat}' et privilégiez des alternatives moins coûteuses.")
    if "transport" in by_cat and by_cat["transport"] > 0:
        lines.append("- Regroupez vos déplacements et évitez les trajets courts en taxi/ride-hailing si possible.")
    lines.append("- Notez vos dépenses chaque jour pour éviter les achats impulsifs.")
    lines.append("- Re-vérifiez vos abonnements (Netflix/Spotify/icloud…) et résiliez ceux inutilisés.")

    return "\n".join(lines)

def generate_ai_advice(summary: Dict, objective: str = "") -> str:
    """
    Reliable: always returns something.
    If OPENAI_API_KEY is provided, you may later replace this with a real LLM call.
    For now: perfect stability via local fallback.
    """
    # Keep it stable by default
    return _local_advice(summary, objective)
