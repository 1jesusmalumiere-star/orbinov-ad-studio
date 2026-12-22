import base64
import json
import re
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import streamlit as st

# ==============================================================================
# CONFIGURATION & CONSTANTES MÉTIER (ORBINOV + ANDROMEDA 2.0 + JUNIOR MONKOUN)
# ==============================================================================

st.set_page_config(
    page_title="ORBINOV Ad Studio V2 — Mode Pilote IA",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
PROFILES_FILE = BASE_DIR / "orbinov_api_profiles.json"
PROJECTS_DIR = BASE_DIR / "projets_orbinov"
PROJECTS_DIR.mkdir(exist_ok=True)

DEFAULT_GEMINI_MODELS = [
    "gemini-4-hydrogen",
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash",
]

STYLES_VISUELS = [
    "Style 1 — Solaire Organique & Pureté",
    "Style 2 — Documentaire Urbain & Commerce Réel",
    "Style 3 — Gastronomie & Lifestyle Chaleureux",
    "Style 4 — Métaphore Visuelle & Performance",
    "Style 5 — Lifestyle Café + Horlogerie / Architecture 3D & Motion",
    "Style 6 — Luxe Agence & Cascade 3D Haute Énergie",
]

END_CARDS = [
    "End-Card Architecturale Sombre (Prestige)",
    "End-Card Performance Titane & Rayons Dorés (Tech & Business)",
    "End-Card Éditoriale Lumineuse Crème & Pierre (Beauté & Bien-être)",
    "Réutilisation d'une End-Card existante du client",
]

DEFAULT_ANGLES = [
    {
        "id": "spot_1",
        "code": "Spot 1",
        "angle": "Problème / Choc Stop-Scroll",
        "funnel": "TOFU (Découverte)",
        "style": STYLES_VISUELS[5],
        "voix": "Masculine grave, posée et dynamique",
        "motion": True,
        "end_card": END_CARDS[0],
        "afficher_prix": False,
    },
    {
        "id": "spot_2",
        "code": "Spot 2",
        "angle": "Transformation / Avant-Après",
        "funnel": "TOFU → Désir",
        "style": STYLES_VISUELS[0],
        "voix": "Féminine vive, chaleureuse et assurée",
        "motion": False,
        "end_card": END_CARDS[2],
        "afficher_prix": False,
    },
    {
        "id": "spot_3",
        "code": "Spot 3",
        "angle": "Preuve Sociale & Crédibilité",
        "funnel": "MOFU (Considération)",
        "style": STYLES_VISUELS[1],
        "voix": "Masculine naturelle, crédible et terrain",
        "motion": False,
        "end_card": END_CARDS[1],
        "afficher_prix": False,
    },
    {
        "id": "spot_4",
        "code": "Spot 4",
        "angle": "Levée d'Objection (« Même si... »)",
        "funnel": "MOFU (Considération)",
        "style": STYLES_VISUELS[4],
        "voix": "Féminine rassurante, claire et directe",
        "motion": True,
        "end_card": END_CARDS[1],
        "afficher_prix": False,
    },
    {
        "id": "spot_5",
        "code": "Spot 5",
        "angle": "Coût d'Opportunité / Effet Miroir",
        "funnel": "Désir / Urgence",
        "style": STYLES_VISUELS[3],
        "voix": "Masculine incisive et rythmée",
        "motion": True,
        "end_card": END_CARDS[0],
        "afficher_prix": False,
    },
    {
        "id": "spot_6",
        "code": "Spot 6",
        "angle": "Offre Irrésistible & Action Directe",
        "funnel": "BOFU (Conversion)",
        "style": STYLES_VISUELS[2],
        "voix": "Féminine dynamique et orientée action",
        "motion": True,
        "end_card": END_CARDS[1],
        "afficher_prix": True,
    },
]

DEFAULT_SYSTEM_MEMORY = """RÈGLES SYSTÈME NON NÉGOCIABLES (MÉTHODE ORBINOV + ANDROMEDA 2.0 + JUNIOR MONKOUN) :

1. RÔLE DE DIRECTEUR CRÉATIF PROACTIF :
- Ne te contente jamais de recopier les infos brutes de l'utilisateur : analyse-les, élève le niveau stratégique, clarifie le positionnement, trouve les douleurs psychologiques profondes et propose les meilleurs choix créatifs adaptés au secteur.

2. LOGIQUE META ANDROMEDA 2.0 (DIVERSIFICATION RÉELLE) :
- La créative EST le ciblage : l'algorithme lit l'image, le visage, le décor, le texte et le son.
- Deux publicités avec le même visage, le même décor ou le même message comptent comme UNE SEULE idée.
- Chaque spot d'une même campagne DOIT porter un trio distinct : 1 sous-persona/moment de vie précis + 1 visage/profil différent + 1 situation/décor différent.
- Signal clair dès 0:00 (première image + première phrase) : on doit comprendre immédiatement pour qui c'est et quel problème/désir est traité.

3. RÈGLE PRODUIT & CONVERSION :
- Le vrai produit du client (ou sa preuve visuelle tangible) doit apparaître clairement dans TOUTES les créatives, quel que soit l'angle.
- Structure 4 temps (25–30 s, 55–75 mots) : Stop-Scroll (0–2 s) → Tension/Problème (2–9 s) → Basculement & Preuve Visuelle (9–19 s) → Conversion simple (19–30 s).
- Bannir tous les clichés : « Dans un monde où... », « Ne cherchez plus », « Découvrez la révolution », « Mais ce n'est pas tout », « N'attendez plus », « Votre partenaire de confiance », « Votre satisfaction, notre priorité ».
- Respect strict des politiques Meta Ads (zéro accusation personnelle agressive, zéro promesse médicale irréaliste).

4. FILTRE ANTI-FAILLES VISUEL & AUDIO (IMAGES 9:16 & VIDÉO FLOW / VIDS) :
- Réalisme optique Sony FX3, lumière naturelle vivante et authentique, textures de peau réelles. Bannir : « 8K, unreal engine, octane render », rendu plastique IA.
- ZÉRO code couleur hexadécimal (#...) dans les prompts : décrire les couleurs en anglais naturel.
- Projection locale crédible adaptée au pays/ville de la cible (tenues adaptées au climat, décors et personnages authentiques).
- 1 seule action physique simple et ancrée par clip (zéro double geste de mains complexe, poignets et mains bien dans le cadre).
- Sur tout plan humain silencieux : verrouiller « mouth strictly closed, zero speaking, zero lip movement » et l'émotion exacte jusqu'à la dernière image.
- Sur les textes, chiffres 3D, écrans et End-Card : verrouiller « strictly preserve exact spelling, logo geometry, and digits unchanged with zero morphing ».
- Durées en secondes entières uniquement : 3 s à 10 s pour Google Flow (Omni 2.1), ou 3 s à 7 s par image de départ dans Google Vids.
- Interdiction absolue des bruits « whoosh », « swoosh », « slash », « pop ».
- Chaque prompt vidéo se termine par : "Pure clean silence; strictly zero speech, zero voices, zero sighs, zero notification dings, zero loud whooshes, zero swoosh, zero music."
"""

CHECKLIST_ITEMS = [
    "1. Test des 2 premières secondes : l'accroche visuelle capte-t-elle l'attention sans le son dès 0:00 ?",
    "2. Zéro seconde morte : l'attaque vocale et le mouvement démarrent-ils immédiatement entre 0:00 et 0:01 ?",
    "3. Équilibre acoustique : chaque mot est-il parfaitement intelligible sur un haut-parleur de téléphone à 50 % ?",
    "4. Intégrité anatomique & textuelle : mains, visages, orthographe et chiffres 100 % propres (zéro morphing) ?",
    "5. Lisibilité de l'End-Card : WhatsApp, contacts et mot-clé d'action stables et lisibles au moins 4 secondes ?",
    "6. Zone de sécurité mobile 9:16 : aucun texte ou logo critique caché par les icônes TikTok/Reels ou la légende ?",
    "7. Conformité Meta Ads : zéro formulation agressive, promesse trompeuse ou allégation interdite ?",
]


# ==============================================================================
# PERSISTANCE & UTILITAIRES
# ==============================================================================

def load_api_profiles() -> List[Dict[str, str]]:
    if PROFILES_FILE.exists():
        try:
            data = json.loads(PROFILES_FILE.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except Exception:
            pass
    return []


def save_api_profiles(profiles: List[Dict[str, str]]) -> None:
    try:
        PROFILES_FILE.write_text(
            json.dumps(profiles, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    except Exception:
        pass


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_") or "projet_client"


def create_empty_project() -> Dict[str, Any]:
    spots = {}
    for item in DEFAULT_ANGLES:
        spots[item["id"]] = {
            **item,
            "persona_specifique": "",
            "decor_specifique": "",
            "pourquoi_ca_vend": "",
            "script_brut": "",
            "script_poli": "",
            "pack_suno": "",
            "pack_flow_music": "",
            "audio_nom": "",
            "audio_duree_sec": 0.0,
            "prompts_images": "",
            "prompts_video": "",
            "ad_copy": "",
        }
    return {
        "project_name": "",
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "raw_input": "",
        "ai_diagnosis": "",
        "brief": {
            "marque": "",
            "secteur": "",
            "produit": "",
            "cible": "",
            "localisation": "Cameroun / Afrique francophone",
            "probleme": "",
            "offre_prix": "",
            "cta": "",
            "coordonnees": "",
            "couleurs_matieres": "",
            "nb_spots": 5,
        },
        "images_audit": "",
        "images_list": [],
        "mega_prompt_lmarena": "",
        "spots": spots,
        "system_memory": DEFAULT_SYSTEM_MEMORY,
        "checklist": {str(i): False for i in range(len(CHECKLIST_ITEMS))},
        "benchmark_logs": [],
    }


def get_audio_duration_seconds(audio_bytes: bytes) -> Optional[float]:
    try:
        from io import BytesIO
        from mutagen import File as MutagenFile

        audio = MutagenFile(BytesIO(audio_bytes))
        if audio is not None and audio.info is not None:
            return round(float(audio.info.length), 2)
    except Exception:
        pass
    return None


def guess_mime_type(filename: str, fallback: str = "application/octet-stream") -> str:
    ext = Path(filename).suffix.lower()
    return {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".mp3": "audio/mpeg",
        ".wav": "audio/wav",
        ".m4a": "audio/mp4",
        ".ogg": "audio/ogg",
    }.get(ext, fallback)


def extract_json_object(raw_text: str) -> Optional[Dict[str, Any]]:
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except Exception:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except Exception:
                return None
    return None


# ==============================================================================
# CLIENT IA UNIFIÉ
# ==============================================================================

def list_available_models(provider: str, api_key: str, base_url: str = "") -> Tuple[List[str], str]:
    if not api_key.strip():
        return [], "Ajoute d'abord une clé API."
    start = time.time()
    try:
        if provider == "Google AI Studio (Gemini)":
            from google import genai

            client = genai.Client(api_key=api_key.strip())
            models = []
            for m in client.models.list():
                name = getattr(m, "name", "") or ""
                if name.startswith("models/"):
                    name = name.replace("models/", "", 1)
                if name and ("gemini" in name.lower() or "gemma" in name.lower()):
                    models.append(name)
            models = sorted(list(dict.fromkeys(models)), reverse=True)
            elapsed = round(time.time() - start, 2)
            return models or DEFAULT_GEMINI_MODELS, f"OK en {elapsed} s ({len(models)} modèles détectés)."
        else:
            from openai import OpenAI

            url = base_url.strip() or (
                "https://openrouter.ai/api/v1"
                if "OpenRouter" in provider
                else "https://api.arena.ai/v1"
            )
            client = OpenAI(api_key=api_key.strip(), base_url=url)
            resp = client.models.list()
            models = sorted([m.id for m in resp.data if getattr(m, "id", None)])
            elapsed = round(time.time() - start, 2)
            return models, f"OK en {elapsed} s ({len(models)} modèles détectés)."
    except Exception as e:
        return [], f"Erreur : {e}"


def call_ai(
    profile: Dict[str, str],
    model: str,
    system_instruction: str,
    user_prompt: str,
    images: Optional[List[Tuple[str, bytes, str]]] = None,
    audio: Optional[Tuple[str, bytes, str]] = None,
    temperature: float = 0.7,
    expect_json: bool = False,
) -> Tuple[str, float]:
    provider = profile.get("provider", "Google AI Studio (Gemini)")
    api_key = profile.get("api_key", "").strip()
    base_url = profile.get("base_url", "").strip()

    if not api_key:
        raise ValueError("Aucune clé API configurée pour le profil actif.")

    t0 = time.time()

    if provider == "Google AI Studio (Gemini)":
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=api_key)
        contents: List[Any] = [user_prompt]

        if images:
            for fname, img_bytes, mime in images:
                contents.append(f"[IMAGE CLIENT : {fname}]")
                contents.append(types.Part.from_bytes(data=img_bytes, mime_type=mime))

        if audio:
            fname, aud_bytes, mime = audio
            contents.append(f"[FICHIER AUDIO FINAL : {fname}]")
            contents.append(types.Part.from_bytes(data=aud_bytes, mime_type=mime))

        cfg_kwargs: Dict[str, Any] = {
            "system_instruction": system_instruction,
            "temperature": temperature,
        }
        if expect_json:
            cfg_kwargs["response_mime_type"] = "application/json"

        response = client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(**cfg_kwargs),
        )
        return (response.text or "").strip(), round(time.time() - t0, 2)

    else:
        if audio:
            raise ValueError(
                "L'écoute directe d'un MP3/WAV nécessite un profil 'Google AI Studio (Gemini)'."
            )
        from openai import OpenAI

        url = base_url or (
            "https://openrouter.ai/api/v1"
            if "OpenRouter" in provider
            else "https://api.arena.ai/v1"
        )
        client = OpenAI(api_key=api_key, base_url=url)

        if images:
            user_content: Any = [{"type": "text", "text": user_prompt}]
            for fname, img_bytes, mime in images:
                b64 = base64.b64encode(img_bytes).decode("utf-8")
                user_content.append({"type": "text", "text": f"[IMAGE CLIENT : {fname}]"})
                user_content.append(
                    {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}}
                )
        else:
            user_content = user_prompt

        resp = client.chat.completions.create(
            model=model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": user_content},
            ],
        )
        return (resp.choices[0].message.content or "").strip(), round(time.time() - t0, 2)


def log_benchmark(project: Dict[str, Any], step: str, profile_name: str, model: str, elapsed: float) -> None:
    project.setdefault("benchmark_logs", []).insert(
        0,
        {
            "heure": datetime.now().strftime("%H:%M:%S"),
            "etape": step,
            "compte": profile_name,
            "modele": model,
            "duree_sec": elapsed,
        },
    )
    project["benchmark_logs"] = project["benchmark_logs"][:30]


# ==============================================================================
# CONSTRUCTEURS DE CONTEXTE
# ==============================================================================

def build_brief_summary(project: Dict[str, Any]) -> str:
    b = project["brief"]
    return "\n".join(
        [
            f"- Marque : {b.get('marque') or '[À préciser]'}",
            f"- Secteur : {b.get('secteur') or '[À préciser]'}",
            f"- Produit / Service : {b.get('produit') or '[À préciser]'}",
            f"- Cible : {b.get('cible') or '[À préciser]'}",
            f"- Localisation : {b.get('localisation') or '[À préciser]'}",
            f"- Douleur / Problème : {b.get('probleme') or '[À préciser]'}",
            f"- Offre / Prix : {b.get('offre_prix') or '[Optionnel]'}",
            f"- CTA : {b.get('cta') or '[À préciser]'}",
            f"- Coordonnées End-Card : {b.get('coordonnees') or '[À préciser]'}",
            f"- Couleurs & matières (sans hex) : {b.get('couleurs_matieres') or '[Adaptées au secteur]'}",
        ]
    )


def build_other_spots_context(project: Dict[str, Any], current_spot_id: str) -> str:
    lines = []
    for sid, s in project["spots"].items():
        if sid == current_spot_id:
            continue
        if s.get("decor_specifique") or s.get("prompts_images") or s.get("script_brut"):
            snippet = (s.get("decor_specifique") or s.get("persona_specifique") or s.get("script_brut"))[:180].replace("\n", " ")
            lines.append(f"- {s['code']} ({s['angle']} | {s['style']}) : {snippet}")
    if not lines:
        return "Aucun autre spot déjà figé."
    return "DÉCORS & PERSONAS DÉJÀ PRIS PAR LES AUTRES SPOTS (INTERDICTION DE RÉPÉTER) :\n" + "\n".join(lines)


def build_lmarena_prompt(project: Dict[str, Any]) -> str:
    nb = project["brief"].get("nb_spots", 5)
    angles_txt = []
    for item in DEFAULT_ANGLES[:nb]:
        s = project["spots"][item["id"]]
        angles_txt.append(
            f"- {s['code']} : {s['angle']} ({s['funnel']}) | Persona : {s.get('persona_specifique') or 'Distinct'} | "
            f"Style : {s['style']} | Prix affiché : {'OUI' if s.get('afficher_prix') else 'NON'}"
        )
    audit = project.get("images_audit", "").strip()
    audit_part = f"\nSYNTHÈSE DES VRAIES PHOTOS CLIENT :\n{audit[:2000]}\n" if audit else ""
    return f"""Tu es un Directeur Créatif & Stratège Meta Ads (Andromeda 2.0) spécialisé en spots vidéo 25–30 s ultra-vendeurs.

BRIEF PRO AMÉLIORÉ :
{build_brief_summary(project)}
{audit_part}
Génère {nb} scripts complets (55–75 mots chacun) radicalement distincts pour Andromeda 2.0 :
{chr(10).join(angles_txt)}

Règles : Hook immédiat dès 0:00, zéro cliché ("Dans un monde où...", "Ne cherchez plus", "Découvrez la révolution"), 1 persona + 1 décor différent par spot, produit réel visible partout, conforme Meta Ads, CTA exact en fin de script."""


def build_full_campaign_markdown(project: Dict[str, Any]) -> str:
    b = project["brief"]
    out = [
        f"# Campagne Publicitaire — {b.get('marque') or 'Client'}",
        f"_Généré avec ORBINOV Ad Studio V2 le {datetime.now().strftime('%d/%m/%Y %H:%M')}_\n",
        "## 1. Brief Pro Structuré",
        build_brief_summary(project),
        "",
    ]
    if project.get("ai_diagnosis"):
        out += ["## 2. Recommandations Stratégiques du Directeur Créatif IA", project["ai_diagnosis"], ""]
    if project.get("images_audit"):
        out += ["## 3. Audit du Lot d'Images Client", project["images_audit"], ""]

    nb = b.get("nb_spots", 5)
    for item in DEFAULT_ANGLES[:nb]:
        s = project["spots"][item["id"]]
        out += [
            f"## {s['code']} — {s['angle']} ({s['funnel']})",
            f"- **Persona / Moment de vie** : {s.get('persona_specifique') or '—'}",
            f"- **Décor / Univers** : {s.get('decor_specifique') or '—'}",
            f"- **Style visuel** : {s['style']}",
            f"- **Voix** : {s['voix']}",
            f"- **End-Card** : {s['end_card']}",
            "",
        ]
        for title, field in [
            ("Script", "script_brut"),
            ("Script poli (Voix-Off)", "script_poli"),
            ("Pack Suno Pro", "pack_suno"),
            ("Google Flow Music", "pack_flow_music"),
            ("Prompts Images Ingrédients 9:16", "prompts_images"),
            ("Prompts Vidéo & Guide CapCut", "prompts_video"),
            ("Textes Pub (Facebook / TikTok)", "ad_copy"),
        ]:
            if s.get(field):
                out += [f"### {title}", s[field], ""]
    return "\n".join(out)


# ==============================================================================
# INITIALISATION SESSION
# ==============================================================================

if "project" not in st.session_state:
    st.session_state.project = create_empty_project()
if "api_profiles" not in st.session_state:
    st.session_state.api_profiles = load_api_profiles()
if "detected_models" not in st.session_state:
    st.session_state.detected_models = DEFAULT_GEMINI_MODELS.copy()

project = st.session_state.project


# ==============================================================================
# BARRE LATÉRALE : COMPTES API + SAUVEGARDE / IMPORT CLOUD (.JSON)
# ==============================================================================

with st.sidebar:
    st.title("🎬 ORBINOV Studio V2")
    st.caption("Mode Pilote IA • Zéro saisie fastidieuse")

    st.subheader("🔑 Connexion API (1 seule clé suffit)")
    profiles = st.session_state.api_profiles
    profile_names = [p["name"] for p in profiles]

    active_profile: Optional[Dict[str, str]] = None
    if profile_names:
        selected_name = st.selectbox("Compte actif (1 clic)", options=profile_names, key="active_profile_name")
        active_profile = next((p for p in profiles if p["name"] == selected_name), None)
        if active_profile:
            masked = active_profile["api_key"][:6] + "..." + active_profile["api_key"][-4:] if len(active_profile["api_key"]) > 10 else "****"
            st.success(f"✅ Actif : **{active_profile['name']}** (`{masked}`)")
            st.caption(f"Fournisseur : {active_profile['provider']}")
    else:
        st.info("Colle ta clé Google AI Studio (Gemini) ci-dessous puis clique sur **Activer / Enregistrer**.")

    with st.expander("➕ Ajouter ou changer de clé API", expanded=not bool(profile_names)):
        new_provider = st.selectbox(
            "1. Choisis le fournisseur",
            ["Google AI Studio (Gemini)", "Arena API (api.arena.ai)", "OpenRouter (Compatible OpenAI)"],
            key="np_p",
        )
        new_key = st.text_input(
            "2. Colle ta clé API ici",
            type="password",
            placeholder="Ex. AIza... ou sk-arena-...",
            key="np_k",
        )
        new_name = st.text_input(
            "3. Nom du compte (optionnel)",
            placeholder="Laisse vide pour nommer automatiquement",
            key="np_n",
        )
        new_url = ""
        if new_provider != "Google AI Studio (Gemini)":
            new_url = st.text_input(
                "URL de base",
                value="https://api.arena.ai/v1" if "Arena" in new_provider else "https://openrouter.ai/api/v1",
                key="np_u",
            )
        c1, c2 = st.columns(2)
        if c1.button("💾 Activer / Enregistrer", type="primary", use_container_width=True):
            if not new_key.strip():
                st.error("Colle d'abord ta clé API dans le champ 2.")
            else:
                auto_name = new_name.strip() or f"{new_provider.split(' ')[0]} #{len(profiles) + 1}"
                updated = [p for p in profiles if p["name"] != auto_name]
                updated.append({
                    "name": auto_name,
                    "provider": new_provider,
                    "api_key": new_key.strip(),
                    "base_url": new_url.strip(),
                })
                st.session_state.api_profiles = updated
                save_api_profiles(updated)
                st.session_state["active_profile_name"] = auto_name
                st.success(f"Clé activée sous « {auto_name} » !")
                st.rerun()
        if active_profile and c2.button("🗑️ Supprimer actif", use_container_width=True):
            updated = [p for p in profiles if p["name"] != active_profile["name"]]
            st.session_state.api_profiles = updated
            save_api_profiles(updated)
            st.rerun()

    if active_profile:
        if st.button("🔍 Tester & lister les modèles", use_container_width=True):
            with st.spinner("Test en cours..."):
                models_found, msg = list_available_models(active_profile["provider"], active_profile["api_key"], active_profile.get("base_url", ""))
            if models_found:
                st.session_state.detected_models = models_found
                st.success(msg)
            else:
                st.error(msg)

        selected_model = st.selectbox("Modèle actif", options=st.session_state.detected_models or DEFAULT_GEMINI_MODELS, index=0)
        custom_model = st.text_input("ID modèle personnalisé (optionnel)", value="", placeholder="Ex. gemini-3.8-flash")
        if custom_model.strip():
            selected_model = custom_model.strip()
    else:
        selected_model = DEFAULT_GEMINI_MODELS[0]

    st.divider()
    st.subheader("☁️ Sauvegarde Projet (Cloud)")
    proj_json = json.dumps(project, ensure_ascii=False, indent=2).encode("utf-8")
    proj_filename = f"projet_{slugify(project['brief'].get('marque') or 'client')}.json"
    st.download_button(
        "⬇️ Sauvegarder le projet (.json)",
        data=proj_json,
        file_name=proj_filename,
        mime="application/json",
        use_container_width=True,
        help="Garde ton projet sur ton PC pour le reprendre n'importe quand, même après mise en veille du serveur.",
    )
    imported_json = st.file_uploader("⬆️ Reprendre un projet (.json)", type=["json"], key="import_proj_json")
    if imported_json is not None and st.button("📂 Charger ce fichier projet", use_container_width=True):
        try:
            loaded = json.loads(imported_json.getvalue().decode("utf-8"))
            base = create_empty_project()
            base.update(loaded)
            st.session_state.project = base
            st.success("Projet restauré !")
            st.rerun()
        except Exception as e:
            st.error(f"Fichier invalide : {e}")

    if st.button("🆕 Nouveau projet vierge", use_container_width=True):
        st.session_state.project = create_empty_project()
        st.rerun()


# ==============================================================================
# CORPS PRINCIPAL : 4 ONGLETS ULTRA-FLUIDES (AI-FIRST)
# ==============================================================================

tab1, tab2, tab3, tab4 = st.tabs(
    [
        "1. 🧠 Cerveau Express (Vrac + Photos)",
        "2. 🎙️ Studio Spot (Script & Pack Sonore)",
        "3. 🎧 Audio MP3 → Images 9:16 → Vidéo & Ad Copy",
        "4. ✅ Checklist, Comparateur & Export",
    ]
)

# ------------------------------------------------------------------------------
# ONGLET 1 : CERVEAU EXPRESS (1 BLOC BRUT + PHOTOS -> TOUT EST STRUCTURÉ PAR L'IA)
# ------------------------------------------------------------------------------
with tab1:
    st.header("1. Dépose tes infos en vrac + photos — l'IA structure et améliore tout")
    st.caption(
        "Plus besoin de remplir 15 cases : colle un message WhatsApp du client, une idée brute ou 3 lignes sur le produit, glisse les photos du client, et laisse le Directeur Créatif IA analyser, améliorer ta pensée et préparer les 5 à 6 spots."
    )

    project["raw_input"] = st.text_area(
        "Tes informations brutes (en vrac : produit, idée, message du client, prix, ville, WhatsApp, objectif...)",
        value=project.get("raw_input", ""),
        height=170,
        placeholder=(
            "Exemple : Un client à Yaoundé vend un savon naturel au curcuma et miel à 5 000 FCFA pour femmes ayant taches et teint terne. "
            "Il veut recevoir des commandes sur WhatsApp (+237 ...). Je veux des pubs très crédibles, pas clichés, qui montrent vraiment le produit."
        ),
    )

    c_opt1, c_opt2 = st.columns([2, 1])
    with c_opt1:
        uploaded_imgs = st.file_uploader(
            "Lot de photos brutes du client (optionnel mais recommandé — produits, boutique, logo...)",
            type=["png", "jpg", "jpeg", "webp"],
            accept_multiple_files=True,
            key="v2_images_uploader",
        )
    with c_opt2:
        nb_spots = st.radio(
            "Nombre d'angles / spots à proposer",
            options=[5, 6],
            index=0 if project["brief"].get("nb_spots", 5) == 5 else 1,
            horizontal=True,
        )
        project["brief"]["nb_spots"] = nb_spots

    if uploaded_imgs:
        cols = st.columns(min(5, len(uploaded_imgs)))
        for idx, img_file in enumerate(uploaded_imgs):
            with cols[idx % len(cols)]:
                st.image(img_file, caption=f"CLIENT_IMG_{idx+1:02d}", use_container_width=True)

    if st.button("🚀 Analyser, Améliorer & Générer toute la Stratégie (5–6 Spots)", type="primary", use_container_width=True):
        if not active_profile:
            st.error("Ajoute et sélectionne d'abord ta clé Google AI Studio dans la barre latérale.")
        elif not project["raw_input"].strip() and not uploaded_imgs:
            st.warning("Écris au moins quelques lignes d'infos brutes ou importe des photos du client.")
        else:
            img_payload = []
            names_list = []
            if uploaded_imgs:
                for idx, f in enumerate(uploaded_imgs):
                    tag = f"CLIENT_IMG_{idx+1:02d}_{f.name}"
                    names_list.append(tag)
                    img_payload.append((tag, f.getvalue(), guess_mime_type(f.name, "image/jpeg")))

            styles_list_str = "\n".join(f"- {s}" for s in STYLES_VISUELS)
            endcards_list_str = "\n".join(f"- {e}" for e in END_CARDS)

            master_prompt = f"""Analyse les informations brutes ci-dessous (et les photos client jointes s'il y en a).
Ne te contente pas de recopier : AMÉLIORE LA PENSÉE du client en vrai Directeur Créatif Meta Ads (Andromeda 2.0 + Junior MonKoun + Méthode ORBINOV) pour maximiser les ventes.

DONNÉES BRUTES FOURNIES :
{project['raw_input'] or '[Voir uniquement les photos client jointes]'}

NOMBRE DE SPOTS À CONCEVOIR : {nb_spots}

STYLES VISUELS AUTORISÉS (choisis un style DIFFÉRENT et parfaitement adapté au secteur pour chaque spot) :
{styles_list_str}

END-CARDS AUTORISÉES :
{endcards_list_str}

RETOURNE UNIQUEMENT UN OBJET JSON VALIDE avec EXACTEMENT cette structure :
{{
  "diagnostic_strategique": "3 à 5 points concrets d'expert : ce qu'il faut améliorer dans l'offre/l'angle, le vrai levier psychologique qui fera vendre ce produit, et ce qu'il faut absolument éviter.",
  "brief": {{
    "marque": "Nom de la marque (ou proposition pro si absent)",
    "secteur": "Secteur précis",
    "produit": "Description claire, concrète et vendeuse du produit/service",
    "cible": "Cible précise et rentable",
    "localisation": "Ville / Pays déduit ou Afrique francophone",
    "probleme": "La vraie douleur émotionnelle et pratique résolue",
    "offre_prix": "Offre / prix détecté (ou suggestion de mise en valeur)",
    "cta": "Appel à l'action simple et direct",
    "coordonnees": "WhatsApp / réseaux / email détectés (ou [À compléter] si absent)",
    "couleurs_matieres": "Palette de couleurs et matières en mots naturels (ZÉRO code #hex)"
  }},
  "audit_images": "Si des images ont été fournies : tableau Markdown (ID | Ce qu'on voit | Statut: UTILISABLE TEL QUEL / À SUBLIMER / À ÉCARTER | Usage recommandé) suivi des PROMPTS DE SUBLIMATION en anglais (9:16, Sony FX3, respect strict du produit réel) pour chaque image À SUBLIMER. Si aucune image fournie : indiquer quelles photos précises demander au client.",
  "spots": [
    {{
      "id": "spot_1",
      "angle": "Nom précis de l'angle marketing (ex. Problème / Choc Stop-Scroll)",
      "funnel": "TOFU (Découverte) / MOFU (Considération) / BOFU (Conversion)",
      "persona_specifique": "Sous-persona & moment de vie précis (DIFFÉRENT des autres spots)",
      "decor_specifique": "Décor principal & visage/profil concret (DIFFÉRENT des autres spots)",
      "style": "Un des 6 Styles Visuels autorisés",
      "voix": "Masculine ou Féminine + tonalité précise (alterner H/F entre les spots)",
      "motion": true,
      "end_card": "Une des End-Cards autorisées",
      "afficher_prix": false,
      "pourquoi_ca_vend": "1 phrase expliquant pourquoi cet angle capte une poche d'audience différente sur Andromeda 2.0",
      "script_brut": "Script complet prêt à l'emploi de 55 à 75 mots (25-30 s), structure 4 temps, Hook choc dès 0:00, langage humain naturel, zéro cliché interdit, CTA exact à la fin."
    }}
  ]
}}
IMPORTANT : Génère exactement {nb_spots} objets dans "spots" avec les id "spot_1" à "spot_{nb_spots}" (le dernier spot peut afficher le prix/offre directe si pertinent)."""

            try:
                with st.spinner("Le Directeur Créatif IA analyse tes infos brutes, audite les photos et conçoit les spots..."):
                    raw_res, elapsed = call_ai(
                        active_profile,
                        selected_model,
                        project["system_memory"],
                        master_prompt,
                        images=img_payload or None,
                        temperature=0.7,
                        expect_json=(active_profile["provider"] == "Google AI Studio (Gemini)"),
                    )
                parsed = extract_json_object(raw_res)
                if not parsed:
                    st.warning("L'IA a répondu en texte libre (JSON non strict). Voici la réponse brute :")
                    st.markdown(raw_res)
                else:
                    project["ai_diagnosis"] = parsed.get("diagnostic_strategique", "")
                    if isinstance(parsed.get("brief"), dict):
                        for k, v in parsed["brief"].items():
                            if k in project["brief"] and v is not None:
                                project["brief"][k] = str(v)
                    project["images_audit"] = parsed.get("audit_images", "")
                    if names_list:
                        project["images_list"] = names_list

                    for idx, sp in enumerate(parsed.get("spots", [])[:6]):
                        sid = f"spot_{idx+1}"
                        if sid in project["spots"]:
                            target = project["spots"][sid]
                            for fld in [
                                "angle", "funnel", "persona_specifique", "decor_specifique",
                                "style", "voix", "end_card", "pourquoi_ca_vend", "script_brut"
                            ]:
                                if sp.get(fld):
                                    target[fld] = str(sp[fld])
                            if "motion" in sp:
                                target["motion"] = bool(sp["motion"])
                            if "afficher_prix" in sp:
                                target["afficher_prix"] = bool(sp["afficher_prix"])

                    project["mega_prompt_lmarena"] = build_lmarena_prompt(project)
                    log_benchmark(project, "Cerveau Express (Brief+Photos+Spots)", active_profile["name"], selected_model, elapsed)
                    st.success(f"Stratégie complète + {nb_spots} spots prêts en {elapsed} s ({active_profile['name']} • {selected_model}) !")
                    st.rerun()
            except Exception as e:
                st.error(f"Erreur : {e}")

    # Affichage des résultats proposés par l'IA (l'utilisateur choisit / ajuste au lieu de tout taper)
    if project.get("ai_diagnosis"):
        st.subheader("💡 Diagnostic & Améliorations proposées par l'IA")
        st.info(project["ai_diagnosis"])

    if project.get("images_audit"):
        with st.expander("🖼️ Audit du Lot d'Images Client & Prompts de Sublimation", expanded=True):
            project["images_audit"] = st.text_area("Audit visuel (éditable)", value=project["images_audit"], height=260)

    if any(project["spots"][f"spot_{i}"].get("script_brut") for i in range(1, nb_spots + 1)):
        st.subheader(f"🎯 Propositions de {nb_spots} Angles Distincts (Andromeda 2.0)")
        for i in range(1, nb_spots + 1):
            s = project["spots"][f"spot_{i}"]
            with st.expander(f"**{s['code']} — {s['angle']}** ({s['funnel']}) • {s['style']}", expanded=(i == 1)):
                st.markdown(
                    f"**Persona / Moment de vie :** {s.get('persona_specifique') or '—'}  \n"
                    f"**Décor & Visage :** {s.get('decor_specifique') or '—'}  \n"
                    f"**Voix :** {s.get('voix')} | **End-Card :** {s.get('end_card')}  \n"
                    f"**Pourquoi ça vend :** _{s.get('pourquoi_ca_vend') or '—'}_"
                )
                st.text_area("Script proposé (modifiable directement)", value=s.get("script_brut", ""), height=120, key=f"t1_sc_{i}", on_change=None)

    with st.expander("🛠️ Voir / Ajuster le Brief structuré (rempli automatiquement par l'IA)", expanded=False):
        b = project["brief"]
        col1, col2 = st.columns(2)
        with col1:
            b["marque"] = st.text_input("Marque", value=b["marque"])
            b["secteur"] = st.text_input("Secteur", value=b["secteur"])
            b["produit"] = st.text_area("Produit / Service", value=b["produit"], height=75)
            b["cible"] = st.text_input("Cible", value=b["cible"])
            b["localisation"] = st.text_input("Localisation", value=b["localisation"])
        with col2:
            b["probleme"] = st.text_area("Problème résolu", value=b["probleme"], height=75)
            b["offre_prix"] = st.text_input("Offre / Prix", value=b["offre_prix"])
            b["cta"] = st.text_input("CTA", value=b["cta"])
            b["coordonnees"] = st.text_input("Coordonnées End-Card", value=b["coordonnees"])
            b["couleurs_matieres"] = st.text_input("Couleurs & matières (sans #hex)", value=b["couleurs_matieres"])

    with st.expander("📋 Pont LMArena (Optionnel : copier le Méga-Prompt enrichi pour LMArena Max)", expanded=False):
        if st.button("Actualiser le Méga-Prompt LMArena"):
            project["mega_prompt_lmarena"] = build_lmarena_prompt(project)
        st.code(project.get("mega_prompt_lmarena") or build_lmarena_prompt(project), language="markdown")


# ------------------------------------------------------------------------------
# ONGLET 2 : STUDIO SPOT (CHOISIR UN SPOT -> 1 CLIC POLISSAGE + PACK SUNO + FLOW MUSIC)
# ------------------------------------------------------------------------------
with tab2:
    st.header("2. Production Audio d'un Spot (Diction + Suno Pro + Flow Music en 1 clic)")
    nb = project["brief"].get("nb_spots", 5)
    spot_ids = [f"spot_{i}" for i in range(1, nb + 1)]
    chosen_id = st.selectbox(
        "Choisis le Spot à produire",
        options=spot_ids,
        format_func=lambda k: f"{project['spots'][k]['code']} — {project['spots'][k]['angle']} ({project['spots'][k]['funnel']})",
        key="v2_tab2_spot",
    )
    sp = project["spots"][chosen_id]

    st.caption(f"Style : **{sp['style']}** • Voix : **{sp['voix']}** • Persona : **{sp.get('persona_specifique') or 'À définir'}**")

    sp["script_brut"] = st.text_area(
        f"Script de {sp['code']} (pré-rempli par l'IA, ou colle ici une version améliorée sur LMArena Max)",
        value=sp.get("script_brut", ""),
        height=140,
        key=f"v2_sb_{chosen_id}",
    )

    if st.button("⚡ Tout préparer pour l'Audio en 1 clic (Diction #2 + Pack Suno Pro #3A + Flow Music #3B)", type="primary", use_container_width=True):
        if not active_profile or not sp["script_brut"].strip():
            st.warning("Vérifie ta clé API dans la barre latérale et assure-toi qu'un script est présent.")
        else:
            combo_prompt = f"""À partir du script publicitaire ci-dessous pour la marque {project['brief'].get('marque') or '[MARQUE]'} ({sp['code']} — {sp['angle']}), prépare en une seule fois les 3 livrables audio prêts à copier-coller.

SCRIPT SOURCE :
{sp['script_brut']}

SECTEUR : {project['brief'].get('secteur') or 'Commercial'}
VOIX : {sp['voix']}
STYLE : {sp['style']}

RETOURNE UNIQUEMENT UN JSON VALIDE avec ces 3 clés :
{{
  "script_poli": "Version finale polie pour voix off (25-30 s, zéro mot inutile, micro-pauses '...' et '—' avant les mots psychologiques clés, écriture phonétique si besoin ex. 'Wat-Sap').",
  "pack_suno": "Pack Suno Pro complet avec les 3 blocs clairement séparés :\\n1. LYRICS (4 sections balisées en anglais : [Intro - Spoken Word, crisp driving tactile pulse, razor-sharp diction, voice strictly upfront], [Part 1 - Spoken Word, sharp micro-pause then energetic warm lift, psychological emphasis], [Part 2 - Spoken Word, confident driving string lift, crystal-clear authoritative articulation], [Outro - Spoken Word, clean focused drop for total vocal clarity, crisp final chord resolve], [Clean fade], [End] en gardant exactement le script poli)\\n2. STYLE (en anglais, 110-118 BPM dynamique adapté au secteur, jamais lent, voix au premier plan)\\n3. EXCLUDE STYLES (en anglais : slow, slow tempo, sleepy, sluggish, ballad, ambient drone, singing, sung vocals, chorus, choir, rap, auto-tune, robotic voice, loud music, overpowering instrumental, heavy drums, whoosh, swoosh, pop, heavy reverb, slurred speech, mumbled words, swallowed syllables, rushed diction, monotone).",
  "pack_flow_music": "Prompt en anglais pour Google Flow Music (strictement instrumental, 115 BPM dynamique adapté au secteur, zéro voix, zéro whoosh, résolution propre sur les 5 dernières secondes)."
}}"""
            try:
                with st.spinner("Polissage vocal + génération Pack Suno Pro & Flow Music..."):
                    raw_res, elapsed = call_ai(
                        active_profile,
                        selected_model,
                        project["system_memory"],
                        combo_prompt,
                        temperature=0.5,
                        expect_json=(active_profile["provider"] == "Google AI Studio (Gemini)"),
                    )
                parsed = extract_json_object(raw_res)
                if parsed:
                    sp["script_poli"] = parsed.get("script_poli", "")
                    sp["pack_suno"] = parsed.get("pack_suno", "")
                    sp["pack_flow_music"] = parsed.get("pack_flow_music", "")
                else:
                    sp["pack_suno"] = raw_res
                log_benchmark(project, f"Pack Audio complet ({sp['code']})", active_profile["name"], selected_model, elapsed)
                st.success(f"Pack audio complet généré en {elapsed} s !")
                st.rerun()
            except Exception as e:
                st.error(f"Erreur : {e}")

    if sp.get("script_poli"):
        st.subheader("🎙️ Script Poli (à copier dans ElevenLabs / Google AI Studio TTS)")
        st.code(sp["script_poli"], language="text")

    c_aud1, c_aud2 = st.columns(2)
    with c_aud1:
        if sp.get("pack_suno"):
            st.subheader("🎵 Option A — Pack Suno Pro (Audio Ingredient)")
            st.text_area("Suno Pro (Lyrics + Style + Exclude)", value=sp["pack_suno"], height=260, key=f"v2_suno_{chosen_id}")
    with c_aud2:
        if sp.get("pack_flow_music"):
            st.subheader("🎹 Option B — Google Flow Music (Gratuit)")
            st.code(sp["pack_flow_music"], language="text")
        with st.expander("⚙️ Rappel des réglages verrouillés", expanded=True):
            st.markdown(
                "- **ElevenLabs** : Stability `45–50 %` | Speed `1.08–1.12`\n"
                "- **Google AI Studio TTS** : Voix `Charon` (micro proche, sec)\n"
                "- **Suno Pro** : Audio Influence `75–85 %` | Weirdness `15–20 %`"
            )


# ------------------------------------------------------------------------------
# ONGLET 3 : AUDIO MP3 -> IMAGES 9:16 -> VIDÉO FLOW / VIDS + AD COPY
# ------------------------------------------------------------------------------
with tab3:
    st.header("3. Audio MP3 Final → Prompts Images 9:16 → Prompts Vidéo & Textes Pub")
    nb = project["brief"].get("nb_spots", 5)
    spot_ids_3 = [f"spot_{i}" for i in range(1, nb + 1)]
    sid3 = st.selectbox(
        "Spot concerné",
        options=spot_ids_3,
        format_func=lambda k: f"{project['spots'][k]['code']} — {project['spots'][k]['angle']}",
        key="v2_tab3_spot",
    )
    sp3 = project["spots"][sid3]

    audio_file = st.file_uploader(
        f"Glisse le MP3 / WAV final de {sp3['code']} (ElevenLabs, AI Studio ou Suno)",
        type=["mp3", "wav", "m4a", "ogg"],
        key=f"v2_aud_{sid3}",
    )

    audio_bytes: Optional[bytes] = None
    if audio_file is not None:
        audio_bytes = audio_file.getvalue()
        st.audio(audio_bytes)
        dur = get_audio_duration_seconds(audio_bytes)
        sp3["audio_nom"] = audio_file.name
        if dur:
            sp3["audio_duree_sec"] = dur
            st.info(f"Durée exacte détectée : **{dur} secondes** (`{audio_file.name}`)")

    if st.button("🎧 Étape A : Écouter l'audio & générer les Prompts Images Ingrédients 9:16 (#4)", type="primary", use_container_width=True):
        if not active_profile or active_profile["provider"] != "Google AI Studio (Gemini)":
            st.error("Sélectionne un profil 'Google AI Studio (Gemini)' dans la barre latérale pour l'écoute audio native.")
        elif audio_bytes is None:
            st.warning("Importe d'abord le fichier audio MP3/WAV.")
        else:
            duree_txt = f"Durée mesurée : {sp3['audio_duree_sec']} s." if sp3.get("audio_duree_sec") else "Mesure la durée exacte."
            p4 = f"""Écoute l'audio publicitaire joint et mesure sa durée exacte + les timecodes réels de chaque phrase (signale aussi tout silence de fin Suno à couper dans CapCut).
{duree_txt}

BRIEF CLIENT :
{build_brief_summary(project)}

SPOT EN COURS :
- {sp3['code']} — {sp3['angle']} ({sp3['funnel']})
- Style visuel : {sp3['style']}
- Persona : {sp3.get('persona_specifique') or 'Défini dans le brief'}
- Décor : {sp3.get('decor_specifique') or 'Propre au secteur'}
- End-Card : {sp3['end_card']}
- Script : {sp3.get('script_poli') or sp3.get('script_brut') or '[Écouter l’audio]'}

AUDIT DES VRAIES PHOTOS CLIENT :
{project.get('images_audit') or 'Aucune photo client fournie.'}

{build_other_spots_context(project, sid3)}

MISSION :
1. Tableau de découpage audio exact : Scène | Timecode réel | Durée entière Google Flow (3–10 s avec 0,5–1 s de tampon) | Texte parlé | Image Ingrédient.
2. Assure-toi que le VRAI PRODUIT du client apparaît visiblement dans ce spot et que le Hook visuel frappe dès 0:00.
3. Rédige UNIQUEMENT les prompts d'IMAGES INGRÉDIENTS en anglais (format 9:16, prêts pour LM Arena Modèle Max), nomenclature `INGRÉDIENT_00_Hook.png` ... `INGRÉDIENT_XX_EndCard.png`, avec les références de continuité (photos client ou image précédente).
4. Applique strictement le Filtre Anti-Failles (Sony FX3, lumière naturelle, zéro rendu plastique, zéro code #hex, 1 seul univers/produit par image)."""
            try:
                with st.spinner("Écoute de l'audio & création des prompts Images 9:16..."):
                    res, elapsed = call_ai(
                        active_profile,
                        selected_model,
                        project["system_memory"],
                        p4,
                        audio=(audio_file.name, audio_bytes, guess_mime_type(audio_file.name, "audio/mpeg")),
                        temperature=0.6,
                    )
                sp3["prompts_images"] = res
                log_benchmark(project, f"Audio → Images #4 ({sp3['code']})", active_profile["name"], selected_model, elapsed)
                st.success(f"Prompts Images 9:16 prêts en {elapsed} s !")
                st.rerun()
            except Exception as e:
                st.error(f"Erreur : {e}")

    if sp3.get("prompts_images"):
        sp3["prompts_images"] = st.text_area(
            f"Prompts Images Ingrédients 9:16 ({sp3['code']}) — à générer dans LM Arena Max",
            value=sp3["prompts_images"],
            height=300,
            key=f"v2_pimg_{sid3}",
        )

    st.divider()
    c_e1, c_e2 = st.columns(2)
    target_engine = c_e1.radio(
        "Moteur vidéo cible",
        ["Google Flow (Omni 2.1 — 3 s à 10 s)", "Google Vids (3 s à 7 s par Start Frame)"],
        horizontal=True,
        key=f"v2_eng_{sid3}",
    )
    use_motion = c_e2.checkbox(
        "Ajouter Motion Design & Pictogrammes lumineux",
        value=bool(sp3.get("motion", True)),
        key=f"v2_mot_{sid3}",
    )

    if st.button("🎬 Étape B : Générer Prompts Vidéo (#5) + Guide CapCut + Textes Pub (FB & TikTok)", type="primary", use_container_width=True):
        if not active_profile:
            st.error("Configure ta clé API dans la barre latérale.")
        elif not sp3.get("prompts_images", "").strip():
            st.warning("Lance d'abord l'Étape A (Audio → Prompts Images 9:16).")
        else:
            motion_str = "OUI (pictogrammes minimalistes lumineux : scroll, œil, WhatsApp, coche, chrono, onde sonore)" if use_motion else "NON (pur cinéma réaliste sans icônes)"
            p5_combo = f"""Toutes les Images Ingrédients de {sp3['code']} sont validées.
Produis en une seule réponse structurée :
PARTIE 1 — TOUS LES PROMPTS VIDÉO en anglais pour {target_engine} (1 clip dédié par Image Ingrédient en Start Frame, 100–160 mots chacun, Motion Design : {motion_str}, Filtre Anti-Failles complet : 1 seule action simple, bouche fermée sur plans muets, préservation stricte textes/logos/chiffres, zéro #hex, zéro whoosh, fin obligatoire "Pure clean silence; strictly zero speech, zero voices, zero sighs, zero notification dings, zero loud whooshes, zero swoosh, zero music.").
PARTIE 2 — GUIDE EXACT DES COUPES CAPCUT (coupes sèches au timecode, coupe silence fin Suno, speed-ramps, sous-titres coupés sur End-Card).
PARTIE 3 — TEXTES PUBLICITAIRES PRÊTS À COPIER-COLLER :
- **Facebook Ads** : texte principal sobre et vendeur (4–6 lignes, numéro WhatsApp direct dans le texte), 1 Titre court, 1 Description courte, 1 Commentaire épinglé.
- **TikTok / Reels** : légende courte + 5 hashtags ciblés.

CONTEXTE :
{build_brief_summary(project)}
Spot : {sp3['code']} — {sp3['angle']} ({sp3['funnel']}) | Style : {sp3['style']}

IMAGES INGRÉDIENTS VALIDÉES :
{sp3['prompts_images']}"""
            try:
                with st.spinner("Génération des prompts vidéo, guide CapCut et textes pub..."):
                    res, elapsed = call_ai(
                        active_profile,
                        selected_model,
                        project["system_memory"],
                        p5_combo,
                        temperature=0.6,
                    )
                sp3["prompts_video"] = res
                log_benchmark(project, f"Vidéo #5 + Ad Copy ({sp3['code']})", active_profile["name"], selected_model, elapsed)
                st.success(f"Prompts Vidéo + Guide CapCut + Textes Pub prêts en {elapsed} s !")
                st.rerun()
            except Exception as e:
                st.error(f"Erreur : {e}")

    if sp3.get("prompts_video"):
        sp3["prompts_video"] = st.text_area(
            f"Prompts Vidéo, Guide CapCut & Textes Pub ({sp3['code']})",
            value=sp3["prompts_video"],
            height=400,
            key=f"v2_pvid_{sid3}",
        )


# ------------------------------------------------------------------------------
# ONGLET 4 : CHECKLIST, COMPARATEUR COMPTES, MÉMOIRE & EXPORT
# ------------------------------------------------------------------------------
with tab4:
    st.header("4. Checklist Qualité, Comparateur de Comptes & Export Campagne")

    c_chk, c_exp = st.columns([3, 2])
    with c_chk:
        st.subheader("✅ Filtre Anti-Failles avant sponsorisation")
        done = 0
        for i, lbl in enumerate(CHECKLIST_ITEMS):
            v = st.checkbox(lbl, value=project["checklist"].get(str(i), False), key=f"v2_chk_{i}")
            project["checklist"][str(i)] = v
            if v:
                done += 1
        st.progress(done / len(CHECKLIST_ITEMS))

    with c_exp:
        st.subheader("📦 Export complet (.md)")
        md = build_full_campaign_markdown(project)
        st.download_button(
            "⬇️ Télécharger toute la campagne (.md)",
            data=md.encode("utf-8"),
            file_name=f"campagne_{slugify(project['brief'].get('marque') or 'client')}.md",
            mime="text/markdown",
            use_container_width=True,
        )

    st.divider()
    st.subheader("⏱️ Comparateur de tes comptes API (pour tester & former tes apprenants)")
    if project.get("benchmark_logs"):
        st.dataframe(project["benchmark_logs"], use_container_width=True)
    else:
        st.caption("Lance une génération avec Compte 1 puis Compte 2 pour comparer ici les modèles et temps de réponse.")

    st.divider()
    st.subheader("🧠 Mémoire Système (éditable)")
    project["system_memory"] = st.text_area("Règles système ORBINOV + Andromeda 2.0", value=project.get("system_memory", DEFAULT_SYSTEM_MEMORY), height=240)
    if st.button("↩️ Réinitialiser la mémoire par défaut"):
        project["system_memory"] = DEFAULT_SYSTEM_MEMORY
        st.rerun()
