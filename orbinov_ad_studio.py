import base64
import json
import os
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
    page_title="ORBINOV Ad Studio — Multi-Angles Andromeda 2.0",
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

DEFAULT_ANGLES = [
    {
        "id": "spot_1",
        "code": "Spot 1",
        "angle": "Problème / Choc Stop-Scroll",
        "funnel": "TOFU (Découverte)",
        "objectif": "Interpeller dès 0:00 sur une statistique contre-intuitive, une habitude coûteuse ou une friction réelle.",
        "style": "Style 6 — Luxe Agence & Cascade 3D Haute Énergie",
        "voix": "Masculine grave, posée et dynamique",
        "motion": True,
        "end_card": "End-Card Architecturale Sombre (Prestige)",
        "afficher_prix": False,
    },
    {
        "id": "spot_2",
        "code": "Spot 2",
        "angle": "Transformation / Avant-Après",
        "funnel": "TOFU → Désir",
        "objectif": "Montrer un contraste visuel et émotionnel franc entre la situation de blocage initiale et le résultat concret obtenu.",
        "style": "Style 1 — Solaire Organique & Pureté",
        "voix": "Féminine vive, chaleureuse et assurée",
        "motion": False,
        "end_card": "End-Card Éditoriale Lumineuse Crème & Pierre",
        "afficher_prix": False,
    },
    {
        "id": "spot_3",
        "code": "Spot 3",
        "angle": "Preuve Sociale & Crédibilité",
        "funnel": "MOFU (Considération)",
        "objectif": "Rassurer et crédibiliser en montrant que d'autres clients réels ont déjà testé, validé et obtenu des résultats avec le produit au centre.",
        "style": "Style 2 — Documentaire Urbain & Commerce Réel",
        "voix": "Masculine naturelle, crédible et terrain",
        "motion": False,
        "end_card": "End-Card Performance Titane & Rayons Dorés",
        "afficher_prix": False,
    },
    {
        "id": "spot_4",
        "code": "Spot 4",
        "angle": "Levée d'Objection (« Même si... »)",
        "funnel": "MOFU (Considération)",
        "objectif": "Casser le doute n°1 qui freine l'achat (manque de temps, peur de la complexité, méfiance, budget) avec une démonstration ultra-simple.",
        "style": "Style 5 — Lifestyle Café + Horlogerie / Architecture 3D & Motion",
        "voix": "Féminine rassurante, claire et directe",
        "motion": True,
        "end_card": "End-Card Performance Titane & Rayons Dorés",
        "afficher_prix": False,
    },
    {
        "id": "spot_5",
        "code": "Spot 5",
        "angle": "Coût d'Opportunité / Effet Miroir",
        "funnel": "Désir / Urgence",
        "objectif": "Comparer le coût de l'offre à une dépense banale du quotidien ou montrer l'écart entre ceux qui agissent et ceux qui stagnent.",
        "style": "Style 4 — Métaphore Visuelle & Performance",
        "voix": "Masculine incisive et rythmée",
        "motion": True,
        "end_card": "End-Card Architecturale Sombre (Prestige)",
        "afficher_prix": False,
    },
    {
        "id": "spot_6",
        "code": "Spot 6",
        "angle": "Offre Irrésistible & Action Directe",
        "funnel": "BOFU (Conversion)",
        "objectif": "Déclencher le passage à l'action immédiat : offre claire, prix ou avantage exceptionnel, simplicité de commande et CTA direct.",
        "style": "Style 3 — Gastronomie & Lifestyle Chaleureux",
        "voix": "Féminine dynamique et orientée action",
        "motion": True,
        "end_card": "End-Card Performance Titane & Rayons Dorés",
        "afficher_prix": True,
    },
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

DEFAULT_SYSTEM_MEMORY = """RÈGLES SYSTÈME NON NÉGOCIABLES (MÉTHODE ORBINOV + ANDROMEDA 2.0 + JUNIOR MONKOUN) :

1. LOGIQUE META ANDROMEDA 2.0 (DIVERSIFICATION RÉELLE) :
- La créative EST le ciblage : l'algorithme lit l'image, le visage, le décor, le texte et le son.
- Deux publicités avec le même visage, le même décor ou le même message comptent comme UNE SEULE idée.
- Chaque spot d'une même campagne DOIT porter un trio distinct : 1 sous-persona/moment de vie précis + 1 visage/profil différent + 1 situation/décor différent.
- Signal clair dès 0:00 (première image + première phrase) : on doit comprendre immédiatement pour qui c'est et quel besoin/doute est traité.

2. RÈGLE PRODUIT & CONVERSION :
- Le vrai produit du client (ou sa preuve visuelle tangible) doit apparaître clairement dans TOUTES les créatives, quel que soit l'angle.
- Structure 4 temps (25–30 s) : Stop-Scroll (0–2 s) → Tension/Problème (2–9 s) → Basculement & Preuve Visuelle (9–19 s) → Conversion simple (19–30 s).
- Bannir tous les clichés publicitaires : « Dans un monde où... », « Ne cherchez plus », « Découvrez la révolution », « Mais ce n'est pas tout », « N'attendez plus », « Votre partenaire de confiance », « Votre satisfaction, notre priorité ».
- Respect strict des politiques Meta Ads (zéro accusation personnelle agressive, zéro promesse médicale irréaliste).

3. FILTRE ANTI-FAILLES VISUEL & AUDIO (IMAGES 9:16 & VIDÉO FLOW / VIDS) :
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
# UTILITAIRES DE PERSISTANCE (PROFILS API & PROJETS CLIENTS)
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
    PROFILES_FILE.write_text(
        json.dumps(profiles, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def slugify(text: str) -> str:
    text = text.strip().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_") or "projet_client"


def list_saved_projects() -> List[str]:
    return sorted([p.stem for p in PROJECTS_DIR.glob("*.json")], reverse=True)


def create_empty_project() -> Dict[str, Any]:
    spots = {}
    for item in DEFAULT_ANGLES:
        spots[item["id"]] = {
            **item,
            "persona_specifique": "",
            "decor_specifique": "",
            "script_brut": "",
            "script_poli": "",
            "pack_suno": "",
            "pack_flow_music": "",
            "audio_nom": "",
            "audio_duree_sec": 0.0,
            "prompts_images": "",
            "prompts_video": "",
            "ad_copy": "",
            "last_provider_info": "",
        }
    return {
        "project_name": "",
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "brief": {
            "marque": "",
            "secteur": "",
            "produit": "",
            "cible": "",
            "localisation": "Yaoundé et Douala, Cameroun",
            "probleme": "",
            "offre_prix": "",
            "cta": "Clique sur le lien et écris COMMANDE sur WhatsApp",
            "coordonnees": "",
            "couleurs_matieres": "",
            "assets_notes": "",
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


def save_project_to_disk(project: Dict[str, Any]) -> str:
    marque = project["brief"].get("marque") or "nouveau_client"
    name = project.get("project_name") or f"{datetime.now().strftime('%Y%m%d')}_{slugify(marque)}"
    project["project_name"] = name
    project["updated_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    path = PROJECTS_DIR / f"{name}.json"
    path.write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
    return name


def load_project_from_disk(name: str) -> Dict[str, Any]:
    path = PROJECTS_DIR / f"{name}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    base = create_empty_project()
    base.update(data)
    return base


def get_audio_duration_seconds(audio_bytes: bytes, filename: str) -> Optional[float]:
    """Tente de mesurer la durée exacte de l'audio via mutagen (si installé)."""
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
    mapping = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
        ".mp3": "audio/mpeg",
        ".wav": "audio/wav",
        ".m4a": "audio/mp4",
        ".ogg": "audio/ogg",
        ".aac": "audio/aac",
    }
    return mapping.get(ext, fallback)


# ==============================================================================
# CLIENT IA UNIFIÉ (GOOGLE AI STUDIO GEMINI + OPENROUTER / ARENA API)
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
            return models or DEFAULT_GEMINI_MODELS, f"Connexion réussie en {elapsed} s ({len(models)} modèles trouvés)."

        else:
            from openai import OpenAI

            url = base_url.strip() or (
                "https://openrouter.ai/api/v1"
                if provider == "OpenRouter (Compatible OpenAI)"
                else "https://api.arena.ai/v1"
            )
            client = OpenAI(api_key=api_key.strip(), base_url=url)
            resp = client.models.list()
            models = sorted([m.id for m in resp.data if getattr(m, "id", None)])
            elapsed = round(time.time() - start, 2)
            return models, f"Connexion réussie en {elapsed} s ({len(models)} modèles trouvés)."
    except Exception as e:
        return [], f"Erreur de connexion : {e}"


def call_ai(
    profile: Dict[str, str],
    model: str,
    system_instruction: str,
    user_prompt: str,
    images: Optional[List[Tuple[str, bytes, str]]] = None,
    audio: Optional[Tuple[str, bytes, str]] = None,
    temperature: float = 0.7,
) -> Tuple[str, float]:
    """Appelle le fournisseur IA sélectionné. Images et audio nécessitent Gemini."""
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

        response = client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
            ),
        )
        elapsed = round(time.time() - t0, 2)
        return (response.text or "").strip(), elapsed

    else:
        if audio:
            raise ValueError(
                "L'analyse directe d'un fichier audio MP3/WAV nécessite un profil 'Google AI Studio (Gemini)'. "
                "Bascule sur un profil Gemini dans la barre latérale pour cette étape."
            )

        from openai import OpenAI

        url = base_url or (
            "https://openrouter.ai/api/v1"
            if provider == "OpenRouter (Compatible OpenAI)"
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
        elapsed = round(time.time() - t0, 2)
        text = resp.choices[0].message.content or ""
        return text.strip(), elapsed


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
# GÉNÉRATEURS DE PROMPTS CONTEXTUELS
# ==============================================================================

def build_brief_summary(project: Dict[str, Any]) -> str:
    b = project["brief"]
    lines = [
        f"- Marque : {b.get('marque') or '[Non précisé]'}",
        f"- Secteur : {b.get('secteur') or '[Non précisé]'}",
        f"- Produit / Service : {b.get('produit') or '[Non précisé]'}",
        f"- Cible précise : {b.get('cible') or '[Non précisé]'}",
        f"- Localisation (projection locale) : {b.get('localisation') or '[Non précisé]'}",
        f"- Problème principal résolu : {b.get('probleme') or '[Non précisé]'}",
        f"- Offre / Prix : {b.get('offre_prix') or '[Optionnel]'}",
        f"- CTA exact : {b.get('cta') or '[Non précisé]'}",
        f"- Coordonnées End-Card : {b.get('coordonnees') or '[Non précisé]'}",
        f"- Couleurs & matières de marque (en mots, sans hex) : {b.get('couleurs_matieres') or '[Adaptées au secteur]'}",
        f"- Assets disponibles : {b.get('assets_notes') or '[Voir audit images]'}",
    ]
    return "\n".join(lines)


def build_lmarena_mega_prompt(project: Dict[str, Any]) -> str:
    nb = project["brief"].get("nb_spots", 5)
    active_spots = DEFAULT_ANGLES[:nb]
    angles_block = []
    for item in active_spots:
        s = project["spots"][item["id"]]
        prix_note = "Afficher clairement le prix / l'offre directe ici." if s.get("afficher_prix") else "Ne pas afficher le prix ici (focus désir/preuve/problème)."
        angles_block.append(
            f"{s['code']} — {s['angle']} ({s['funnel']}) | Style visuel prévu : {s['style']} | "
            f"Voix : {s['voix']} | {prix_note}"
        )

    audit_resume = project.get("images_audit", "").strip()
    audit_section = (
        f"\nCONTEXTE VISUEL RÉEL DU CLIENT (issu de l'audit de ses vraies photos) :\n{audit_resume[:2500]}\n"
        if audit_resume
        else ""
    )

    return f"""Tu es un Directeur Créatif et Stratège Meta Ads (Andromeda 2.0 : Facebook, Instagram, TikTok) spécialisé dans les publicités vidéo courtes de 25 à 30 secondes à très forte conversion.

BRIEF CLIENT :
{build_brief_summary(project)}
{audit_section}
MISSION :
Rédige {nb} scripts publicitaires complets (entre 55 et 75 mots chacun, pour 25 à 30 secondes parlées), conçus comme {nb} IDÉES RADICALEMENT DISTINCTES pour Meta Andromeda 2.0 :
{chr(10).join(angles_block)}

RÈGLES OBLIGATOIRES (ZÉRO DOUBLON ALGORITHMIQUE) :
1. Pour chaque spot, définis d'abord en 2 lignes :
   - Sous-persona & moment de vie précis (différent des autres spots)
   - Visage/Profil & Décor principal (différent des autres spots)
   - Comment le vrai produit du client apparaît visuellement dans ce spot.
2. Chaque script doit suivre la structure 4 temps : Stop-Scroll dès 0:00 (0–2 s) → Tension/Problème (2–9 s) → Basculement & Preuve visuelle (9–19 s) → Conversion simple (19–30 s).
3. Signal clair dès la première phrase : le prospect doit savoir immédiatement si la pub lui parle.
4. Langage naturel, humain, crédible, phrases courtes. Interdiction absolue des clichés : "Dans un monde où...", "Ne cherchez plus", "Découvrez la révolution", "Mais ce n'est pas tout", "N'attendez plus".
5. Termine chaque script par le CTA exact et le nom de la marque : {project['brief'].get('marque') or '[MARQUE]'}.
6. Respect strict des règles Meta Ads (zéro accusation personnelle agressive, zéro promesse médicale exagérée)."""


def build_other_spots_context(project: Dict[str, Any], current_spot_id: str) -> str:
    lines = []
    for sid, s in project["spots"].items():
        if sid == current_spot_id:
            continue
        if s.get("prompts_images") or s.get("decor_specifique") or s.get("script_brut"):
            snippet = (s.get("decor_specifique") or s.get("prompts_images") or s.get("script_brut"))[:250].replace("\n", " ")
            lines.append(f"- {s['code']} ({s['angle']} | {s['style']}) : {snippet}...")
    if not lines:
        return "Aucun autre spot généré pour l'instant."
    return "DÉCORS & IDÉES DÉJÀ UTILISÉS DANS LES AUTRES SPOTS (NE PAS RÉPÉTER) :\n" + "\n".join(lines)


def build_full_campaign_markdown(project: Dict[str, Any]) -> str:
    b = project["brief"]
    out = [
        f"# Campagne Publicitaire — {b.get('marque') or 'Client'}",
        f"_Généré avec ORBINOV Ad Studio le {datetime.now().strftime('%d/%m/%Y %H:%M')}_\n",
        "## 1. Brief Client",
        build_brief_summary(project),
        "",
    ]
    if project.get("images_audit"):
        out += ["## 2. Audit du Lot d'Images Client", project["images_audit"], ""]

    nb = b.get("nb_spots", 5)
    for item in DEFAULT_ANGLES[:nb]:
        s = project["spots"][item["id"]]
        out += [
            f"## {s['code']} — {s['angle']} ({s['funnel']})",
            f"- **Style visuel** : {s['style']}",
            f"- **Voix** : {s['voix']}",
            f"- **End-Card** : {s['end_card']}",
            f"- **Audio** : {s.get('audio_nom') or 'Non importé'} ({s.get('audio_duree_sec') or 0} s)",
            "",
        ]
        if s.get("script_brut"):
            out += ["### Script brut", s["script_brut"], ""]
        if s.get("script_poli"):
            out += ["### Script poli (Voix-Off)", s["script_poli"], ""]
        if s.get("pack_suno"):
            out += ["### Pack Suno Pro", s["pack_suno"], ""]
        if s.get("pack_flow_music"):
            out += ["### Prompt Google Flow Music", s["pack_flow_music"], ""]
        if s.get("prompts_images"):
            out += ["### Prompts Images Ingrédients (9:16)", s["prompts_images"], ""]
        if s.get("prompts_video"):
            out += ["### Prompts Vidéo & Guide CapCut", s["prompts_video"], ""]
        if s.get("ad_copy"):
            out += ["### Textes Publicitaires (Facebook / TikTok)", s["ad_copy"], ""]

    return "\n".join(out)


# ==============================================================================
# INITIALISATION DE L'ÉTAT DE SESSION
# ==============================================================================

if "project" not in st.session_state:
    st.session_state.project = create_empty_project()

if "api_profiles" not in st.session_state:
    st.session_state.api_profiles = load_api_profiles()

if "detected_models" not in st.session_state:
    st.session_state.detected_models = DEFAULT_GEMINI_MODELS.copy()

project = st.session_state.project


# ==============================================================================
# BARRE LATÉRALE : MULTI-COMPTES API + PROJETS SAUVEGARDÉS
# ==============================================================================

with st.sidebar:
    st.title("🎬 ORBINOV Ad Studio")
    st.caption("Workflow continu Multi-Angles • Andromeda 2.0")

    st.subheader("🔑 Comptes & Clés API")

    profiles = st.session_state.api_profiles
    profile_names = [p["name"] for p in profiles]

    active_profile: Optional[Dict[str, str]] = None
    if profile_names:
        selected_name = st.selectbox(
            "Compte actif (bascule en 1 clic)",
            options=profile_names,
            key="active_profile_name",
        )
        active_profile = next((p for p in profiles if p["name"] == selected_name), None)
        if active_profile:
            st.caption(f"Fournisseur : **{active_profile['provider']}**")
    else:
        st.info("Ajoute ton premier compte Google AI Studio (gratuit) ci-dessous.")

    with st.expander("➕ Ajouter / Gérer mes comptes API", expanded=not bool(profile_names)):
        new_name = st.text_input(
            "Nom du profil",
            placeholder="Ex. Gemini Compte A (Gratuit) / Compte B (Pro)",
            key="new_prof_name",
        )
        new_provider = st.selectbox(
            "Fournisseur",
            [
                "Google AI Studio (Gemini)",
                "OpenRouter (Compatible OpenAI)",
                "Arena API (api.arena.ai)",
            ],
            key="new_prof_provider",
        )
        new_key = st.text_input("Clé API", type="password", key="new_prof_key")
        new_base_url = ""
        if new_provider != "Google AI Studio (Gemini)":
            default_url = (
                "https://openrouter.ai/api/v1"
                if "OpenRouter" in new_provider
                else "https://api.arena.ai/v1"
            )
            new_base_url = st.text_input("URL de base", value=default_url, key="new_prof_url")

        c1, c2 = st.columns(2)
        if c1.button("💾 Enregistrer", use_container_width=True):
            if new_name.strip() and new_key.strip():
                updated = [p for p in profiles if p["name"] != new_name.strip()]
                updated.append(
                    {
                        "name": new_name.strip(),
                        "provider": new_provider,
                        "api_key": new_key.strip(),
                        "base_url": new_base_url.strip(),
                    }
                )
                st.session_state.api_profiles = updated
                save_api_profiles(updated)
                st.success(f"Profil « {new_name.strip()} » enregistré.")
                st.rerun()
            else:
                st.warning("Renseigne un nom et une clé API.")

        if active_profile and c2.button("🗑️ Supprimer actif", use_container_width=True):
            updated = [p for p in profiles if p["name"] != active_profile["name"]]
            st.session_state.api_profiles = updated
            save_api_profiles(updated)
            st.rerun()

    # Sélecteur de modèle + test dynamique
    if active_profile:
        if st.button("🔍 Tester & lister les modèles du compte", use_container_width=True):
            with st.spinner("Vérification de la clé API..."):
                models_found, msg = list_available_models(
                    active_profile["provider"],
                    active_profile["api_key"],
                    active_profile.get("base_url", ""),
                )
            if models_found:
                st.session_state.detected_models = models_found
                st.success(msg)
            else:
                st.error(msg)

        model_options = st.session_state.detected_models or DEFAULT_GEMINI_MODELS
        selected_model = st.selectbox("Modèle actif", options=model_options, index=0)
        custom_model = st.text_input(
            "Ou saisir un ID de modèle exact (optionnel)",
            value="",
            placeholder="Ex. gemini-3.8-flash",
        )
        if custom_model.strip():
            selected_model = custom_model.strip()
    else:
        selected_model = DEFAULT_GEMINI_MODELS[0]

    st.divider()
    st.subheader("📁 Dossiers Projets Clients")

    saved_list = list_saved_projects()
    if saved_list:
        chosen_proj = st.selectbox("Charger un projet sauvegardé", options=["— Choisir —"] + saved_list)
        if chosen_proj != "— Choisir —" and st.button("📂 Ouvrir ce projet", use_container_width=True):
            st.session_state.project = load_project_from_disk(chosen_proj)
            st.success(f"Projet « {chosen_proj} » chargé.")
            st.rerun()

    col_s1, col_s2 = st.columns(2)
    if col_s1.button("💾 Sauvegarder", use_container_width=True):
        saved_name = save_project_to_disk(project)
        st.success(f"Sauvegardé : {saved_name}")

    if col_s2.button("🆕 Nouveau", use_container_width=True):
        st.session_state.project = create_empty_project()
        st.rerun()

    if project.get("project_name"):
        st.caption(f"Projet actif : `{project['project_name']}`")


# ==============================================================================
# CORPS PRINCIPAL : 6 ONGLETS CONTINUS
# ==============================================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    [
        "1. Brief & Matrice",
        "2. Audit Images Client",
        "3. Scripts & Pont LMArena",
        "4. Audio MP3 → Images 9:16",
        "5. Vidéo Flow/Vids & Ad Copy",
        "6. Checklist, Mémoire & Export",
    ]
)

# ------------------------------------------------------------------------------
# ONGLET 1 : BRIEF & MATRICE MULTI-ANGLES
# ------------------------------------------------------------------------------
with tab1:
    st.header("1. Brief Client & Matrice Campagne (Andromeda 2.0)")
    st.caption(
        "Remplis la fiche une seule fois : toutes les étapes suivantes (Audit Images, Scripts, Audio, Prompts Vidéo et Ad Copy) la garderont en mémoire."
    )

    b = project["brief"]
    c1, c2 = st.columns(2)
    with c1:
        b["marque"] = st.text_input("Nom de la marque / entreprise *", value=b["marque"], placeholder="Ex. Maison Éclat / Le Panier de PiJé")
        b["secteur"] = st.text_input("Secteur d'activité *", value=b["secteur"], placeholder="Ex. Cosmétique naturelle, Mode, Restaurant, Agence...")
        b["produit"] = st.text_area("Produit ou service principal *", value=b["produit"], height=90, placeholder="Décris concrètement le produit, ses bénéfices et sa particularité.")
        b["cible"] = st.text_input("Cible précise *", value=b["cible"], placeholder="Ex. Femmes actives 25–45 ans, entrepreneurs, parents...")
        b["localisation"] = st.text_input("Ville / Pays (projection locale réaliste)", value=b["localisation"])

    with c2:
        b["probleme"] = st.text_area("Problème / friction principale résolue *", value=b["probleme"], height=90, placeholder="Ex. Peau terne, manque de clients, livraisons lentes...")
        b["offre_prix"] = st.text_input("Offre / Prix d'accroche (optionnel)", value=b["offre_prix"], placeholder="Ex. 15 000 FCFA — livraison incluse")
        b["cta"] = st.text_input("Action exacte demandée (CTA) *", value=b["cta"])
        b["coordonnees"] = st.text_input("Coordonnées End-Card (WhatsApp, réseaux, email, slogan)", value=b["coordonnees"], placeholder="Ex. WhatsApp +237 ... | @marque | Slogan")
        b["couleurs_matieres"] = st.text_input(
            "Couleurs & matières de marque (EN MOTS, jamais de codes #hex)",
            value=b["couleurs_matieres"],
            placeholder="Ex. travertin crème, noir charbon mat, ambre doré",
        )

    b["nb_spots"] = st.radio(
        "Nombre de spots distincts à préparer pour cette campagne",
        options=[5, 6],
        index=0 if b.get("nb_spots", 5) == 5 else 1,
        horizontal=True,
        help="5 angles classiques + Spot 6 optionnel dédié à l'Offre Directe / Prix (BOFU).",
    )

    st.subheader("Matrice de Variation Anti-Répétition (1 Spot = 1 Univers distinct)")
    for item in DEFAULT_ANGLES[: b["nb_spots"]]:
        s = project["spots"][item["id"]]
        with st.expander(f"{s['code']} — {s['angle']} ({s['funnel']})", expanded=False):
            col_a, col_b = st.columns(2)
            with col_a:
                s["angle"] = st.text_input("Angle marketing", value=s["angle"], key=f"ang_{item['id']}")
                idx_style = STYLES_VISUELS.index(s["style"]) if s["style"] in STYLES_VISUELS else 0
                s["style"] = st.selectbox("Style visuel (Matrice ORBINOV)", STYLES_VISUELS, index=idx_style, key=f"sty_{item['id']}")
                s["voix"] = st.text_input("Profil de voix recommandé", value=s["voix"], key=f"vx_{item['id']}")
            with col_b:
                idx_ec = END_CARDS.index(s["end_card"]) if s["end_card"] in END_CARDS else 0
                s["end_card"] = st.selectbox("Style d'End-Card", END_CARDS, index=idx_ec, key=f"ec_{item['id']}")
                s["motion"] = st.checkbox("Activer Motion Design & Pictogrammes", value=bool(s["motion"]), key=f"mot_{item['id']}")
                s["afficher_prix"] = st.checkbox("Afficher le prix / offre directe sur ce spot", value=bool(s["afficher_prix"]), key=f"prx_{item['id']}")


# ------------------------------------------------------------------------------
# ONGLET 2 : AUDIT DU LOT D'IMAGES CLIENT
# ------------------------------------------------------------------------------
with tab2:
    st.header("2. Audit & Sublimation du Lot d'Images Client")
    st.caption(
        "Importe les photos brutes du client (produits, boutique, logo, packaging). L'IA les inspecte visuellement pour déterminer ce qui est réutilisable tel quel, à sublimer (avec prompt prêt à l'emploi) ou à écarter."
    )

    uploaded_imgs = st.file_uploader(
        "Importer un lot d'images client (PNG, JPG, WEBP)",
        type=["png", "jpg", "jpeg", "webp"],
        accept_multiple_files=True,
        key="client_images_uploader",
    )

    if uploaded_imgs:
        cols = st.columns(min(4, len(uploaded_imgs)))
        for idx, img_file in enumerate(uploaded_imgs):
            with cols[idx % len(cols)]:
                st.image(img_file, caption=f"CLIENT_IMG_{idx+1:02d} ({img_file.name})", use_container_width=True)

    if st.button("🔎 Analyser tout le lot d'images client", type="primary", use_container_width=True):
        if not active_profile:
            st.error("Configure et sélectionne un profil API dans la barre latérale.")
        elif not uploaded_imgs:
            st.warning("Importe au moins une image du client avant de lancer l'audit.")
        else:
            img_payload = []
            names_list = []
            for idx, f in enumerate(uploaded_imgs):
                tag = f"CLIENT_IMG_{idx+1:02d}_{f.name}"
                names_list.append(tag)
                img_payload.append((tag, f.getvalue(), guess_mime_type(f.name, "image/jpeg")))

            audit_prompt = f"""Analyse visuellement chacune des {len(img_payload)} images fournies par le client en fonction du brief ci-dessous.

BRIEF CLIENT :
{build_brief_summary(project)}

MISSION :
1. Dresse d'abord un TABLEAU RÉCAPITULATIF avec : ID Image | Ce qu'on voit | Statut (UTILISABLE TEL QUEL / À SUBLIMER / À ÉCARTER) | Usage recommandé dans la campagne (ex. Spot 1, Spot 2, Produit principal, End-Card...).
2. Pour CHAQUE image classée « À SUBLIMER », rédige un PROMPT DE RETOUCHE / SUBLIMATION complet en anglais (format 9:16, optique Sony FX3, récupération des vraies couleurs/balance des blancs, fond adapté au secteur, zéro code hexadécimal, respect STRICT de la vraie marque, de l'étiquette et du produit sans inventer d'accessoires).
3. Pour chaque image « À ÉCARTER », explique brièvement la raison concrète (flou, mauvaise lumière, hors sujet...).
4. Termine par une synthèse courte : « Ce que le produit/marque dégage visuellement » afin que les scripts et prompts vidéo restent 100 % fidèles à la réalité du client."""

            try:
                with st.spinner("Audit visuel multimodal en cours..."):
                    result, elapsed = call_ai(
                        active_profile,
                        selected_model,
                        project["system_memory"],
                        audit_prompt,
                        images=img_payload,
                        temperature=0.4,
                    )
                project["images_audit"] = result
                project["images_list"] = names_list
                log_benchmark(project, "Audit Lot Images Client", active_profile["name"], selected_model, elapsed)
                save_project_to_disk(project)
                st.success(f"Audit terminé en {elapsed} s ({active_profile['name']} • {selected_model}).")
            except Exception as e:
                st.error(f"Erreur lors de l'audit : {e}")

    project["images_audit"] = st.text_area(
        "Résultat de l'audit (sauvegardé et réutilisé automatiquement aux étapes suivantes)",
        value=project.get("images_audit", ""),
        height=380,
    )


# ------------------------------------------------------------------------------
# ONGLET 3 : SCRIPTS MULTI-ANGLES, PONT LMARENA & PACK AUDIO (SUNO / FLOW)
# ------------------------------------------------------------------------------
with tab3:
    st.header("3. Génération des Scripts Multi-Angles, Pont LMArena & Pack Sonore")

    col_gen1, col_gen2 = st.columns(2)
    with col_gen1:
        if st.button("📋 Préparer le Méga-Prompt pour LMArena (Modèle Max)", use_container_width=True):
            project["mega_prompt_lmarena"] = build_lmarena_mega_prompt(project)
            save_project_to_disk(project)

    with col_gen2:
        if st.button("⚡ Générer directement les 5–6 scripts dans l'appli", type="primary", use_container_width=True):
            if not active_profile:
                st.error("Configure un compte API dans la barre latérale.")
            else:
                mega = build_lmarena_mega_prompt(project)
                project["mega_prompt_lmarena"] = mega
                try:
                    with st.spinner("Génération de la stratégie et des scripts multi-angles..."):
                        res, elapsed = call_ai(
                            active_profile,
                            selected_model,
                            project["system_memory"],
                            mega,
                            temperature=0.8,
                        )
                    st.session_state["last_all_scripts"] = res
                    log_benchmark(project, "Génération 5-6 Scripts", active_profile["name"], selected_model, elapsed)
                    save_project_to_disk(project)
                    st.success(f"Scripts générés en {elapsed} s ({active_profile['name']} • {selected_model}).")
                except Exception as e:
                    st.error(f"Erreur : {e}")

    if project.get("mega_prompt_lmarena"):
        with st.expander("📋 Méga-Prompt #1 enrichi (prêt à copier-coller dans LMArena Max)", expanded=True):
            st.code(project["mega_prompt_lmarena"], language="markdown")

    if st.session_state.get("last_all_scripts"):
        with st.expander("📝 Proposition complète générée par l'IA (copie chaque script dans son Spot ci-dessous)", expanded=True):
            st.markdown(st.session_state["last_all_scripts"])

    st.divider()
    st.subheader("Verrouiller un Spot, polir la diction & préparer l'habillage sonore")

    nb = project["brief"].get("nb_spots", 5)
    spot_labels = {item["id"]: f"{project['spots'][item['id']]['code']} — {project['spots'][item['id']]['angle']}" for item in DEFAULT_ANGLES[:nb]}
    chosen_spot_id = st.selectbox(
        "Sélectionne le Spot sur lequel travailler",
        options=list(spot_labels.keys()),
        format_func=lambda k: spot_labels[k],
        key="tab3_spot_selector",
    )
    spot = project["spots"][chosen_spot_id]

    c_meta1, c_meta2 = st.columns(2)
    spot["persona_specifique"] = c_meta1.text_input(
        "Sous-persona / moment de vie de ce spot (Andromeda 2.0)",
        value=spot.get("persona_specifique", ""),
        placeholder="Ex. Mère active pressée le matin avant le travail",
        key=f"pers_{chosen_spot_id}",
    )
    spot["decor_specifique"] = c_meta2.text_input(
        "Décor / univers visuel principal de ce spot",
        value=spot.get("decor_specifique", ""),
        placeholder="Ex. Salle de bain lumineuse en travertin crème, lumière matinale",
        key=f"dec_{chosen_spot_id}",
    )

    spot["script_brut"] = st.text_area(
        f"Script validé pour {spot['code']} (colle ici ton script final issu de LMArena ou généré ci-dessus)",
        value=spot.get("script_brut", ""),
        height=150,
        key=f"sbrut_{chosen_spot_id}",
    )

    b1, b2, b3 = st.columns(3)
    if b1.button("🎙️ Polir Diction & Phonétique (#2)", use_container_width=True):
        if not active_profile or not spot["script_brut"].strip():
            st.warning("Vérifie ton profil API et colle d'abord le script brut.")
        else:
            p2 = f"""Voici le script publicitaire choisi pour la marque {project['brief'].get('marque') or '[MARQUE]'} ({spot['code']} — {spot['angle']}) :

{spot['script_brut']}

Améliore ce script pour une voix off publicitaire ultra-persuasive de 25 à 30 secondes :
1. Coupe tout mot inutile pour garder un rythme nerveux et naturel.
2. Place des micro-pauses stratégiques avec "..." ou "—" juste avant les mots psychologiques clés (le chiffre, le problème, le bénéfice, le nom de marque, le CTA).
3. Écris phonétiquement les noms de marque, villes ou plateformes risquant d'être mal prononcés (ex. "Wat-Sap" pour "WhatsApp").
4. Donne UNIQUEMENT la version finale propre prête à être lue dans ElevenLabs ou Google AI Studio TTS."""
            try:
                with st.spinner("Polissage acoustique en cours..."):
                    res, elapsed = call_ai(active_profile, selected_model, project["system_memory"], p2, temperature=0.4)
                spot["script_poli"] = res
                log_benchmark(project, f"Polissage #2 ({spot['code']})", active_profile["name"], selected_model, elapsed)
                save_project_to_disk(project)
                st.success(f"Script poli en {elapsed} s.")
            except Exception as e:
                st.error(f"Erreur : {e}")

    if b2.button("🎵 Générer Pack Suno Pro (#3A)", use_container_width=True):
        script_src = spot["script_poli"].strip() or spot["script_brut"].strip()
        if not active_profile or not script_src:
            st.warning("Vérifie ton profil API et renseigne d'abord un script.")
        else:
            p3a = f"""Transforme le script final ci-dessous en un Pack Suno Pro complet prêt à copier-coller (3 blocs distincts : LYRICS, STYLE, EXCLUDE STYLES) pour accompagner une voix off importée en Audio Ingredient :

SCRIPT FINAL :
{script_src}

SECTEUR : {project['brief'].get('secteur') or 'Commercial'}
VOIX : {spot['voix']}
STYLE SPOT : {spot['style']}

Règles strictes :
1. BLOC LYRICS : Découpe en 4 sections balisées en anglais :
   [Intro - Spoken Word, crisp driving tactile pulse, razor-sharp diction, voice strictly upfront]
   [Part 1 - Spoken Word, sharp micro-pause then energetic warm lift, psychological emphasis]
   [Part 2 - Spoken Word, confident driving string lift, crystal-clear authoritative articulation]
   [Outro - Spoken Word, clean focused drop for total vocal clarity, crisp final chord resolve]
   suivi de [Clean fade] et [End]. Conserve exactement les micro-pauses ("..." et "—") et l'écriture phonétique.
2. BLOC STYLE (en anglais) : Underscore cinématique publicitaire moderne et dynamique (110–118 BPM, jamais lent), cordes graves rythmiques, sub-bass propre sans aigus agressifs, touches de Fender Rhodes chaleureux, pulse tactile vif, montée inspirante et résolution nette — strictement bas sous la voix sèche et au premier plan, adapté au secteur.
3. BLOC EXCLUDE STYLES (en anglais) : slow, slow tempo, sleepy, sluggish, ballad, ambient drone, singing, sung vocals, chorus, choir, rap, auto-tune, robotic voice, loud music, overpowering instrumental, heavy drums, whoosh, swoosh, pop, heavy reverb, slurred speech, mumbled words, swallowed syllables, rushed diction, monotone."""
            try:
                with st.spinner("Génération du Pack Suno Pro..."):
                    res, elapsed = call_ai(active_profile, selected_model, project["system_memory"], p3a, temperature=0.5)
                spot["pack_suno"] = res
                log_benchmark(project, f"Pack Suno #3A ({spot['code']})", active_profile["name"], selected_model, elapsed)
                save_project_to_disk(project)
                st.success(f"Pack Suno généré en {elapsed} s.")
            except Exception as e:
                st.error(f"Erreur : {e}")

    if b3.button("🎹 Générer Flow Music (#3B)", use_container_width=True):
        secteur = project["brief"].get("secteur") or "modern commercial brand"
        spot["pack_flow_music"] = (
            f"Modern dynamic progressive cinematic commercial underscore tailored for {secteur}, "
            "strictly instrumental with zero vocals, energetic 115 BPM forward-moving pulse; "
            "tight rhythmic low strings, warm rounded sub-bass without harsh highs, modern Fender Rhodes motif, "
            "crisp light tactile pulse; builds lively inspiring momentum in the middle and pulls back cleanly "
            "in the final 5 seconds to a warm resolving chord; sleek creative-agency commercial polish, clean studio master. "
            "Strictly no singing, no vocals, no heavy aggressive drums, no loud whooshes, no slow ambient drone."
        )
        save_project_to_disk(project)

    if spot.get("script_poli"):
        spot["script_poli"] = st.text_area("Script poli prêt pour ElevenLabs / Google AI Studio TTS", value=spot["script_poli"], height=130, key=f"spoli_{chosen_spot_id}")

    with st.expander("⚙️ Aide-mémoire réglages voix & Suno Pro", expanded=False):
        st.markdown(
            "- **ElevenLabs** : Stability `45–50 %` | Speed `1.08–1.12`.\n"
            "- **Google AI Studio TTS (Gratuit)** : voix `Charon` (baryton) avec consigne micro proche, sec, appui subtil après chaque micro-pause.\n"
            "- **Suno Pro (Audio Ingredient)** : tailler les silences avant import | Audio Influence `75–85 %` | Weirdness `15–20 %`."
        )

    if spot.get("pack_suno"):
        st.text_area("Pack Suno Pro (#3A)", value=spot["pack_suno"], height=220, key=f"psuno_{chosen_spot_id}")
    if spot.get("pack_flow_music"):
        st.code(spot["pack_flow_music"], language="text")


# ------------------------------------------------------------------------------
# ONGLET 4 : IMPORT AUDIO MP3 & PROMPTS IMAGES INGRÉDIENTS 9:16
# ------------------------------------------------------------------------------
with tab4:
    st.header("4. Import Audio MP3 Final → Timecodes & Prompts Images Ingrédients (9:16)")
    st.caption(
        "Dépose l'audio final (ElevenLabs / AI Studio / Suno). Gemini l'écoute directement avec tout le brief client, l'audit des vraies photos et les autres spots en mémoire."
    )

    nb = project["brief"].get("nb_spots", 5)
    spot_labels_4 = {item["id"]: f"{project['spots'][item['id']]['code']} — {project['spots'][item['id']]['angle']}" for item in DEFAULT_ANGLES[:nb]}
    spot_id_4 = st.selectbox(
        "Spot concerné",
        options=list(spot_labels_4.keys()),
        format_func=lambda k: spot_labels_4[k],
        key="tab4_spot_selector",
    )
    spot4 = project["spots"][spot_id_4]

    audio_file = st.file_uploader(
        f"Importer l'audio final de {spot4['code']} (MP3, WAV, M4A)",
        type=["mp3", "wav", "m4a", "ogg"],
        key=f"audio_up_{spot_id_4}",
    )

    audio_bytes: Optional[bytes] = None
    if audio_file is not None:
        audio_bytes = audio_file.getvalue()
        st.audio(audio_bytes)
        dur = get_audio_duration_seconds(audio_bytes, audio_file.name)
        spot4["audio_nom"] = audio_file.name
        if dur:
            spot4["audio_duree_sec"] = dur
            st.info(f"Durée mesurée automatiquement : **{dur} secondes** (`{audio_file.name}`).")
        else:
            st.caption(f"Fichier chargé : `{audio_file.name}` (Gemini mesurera la durée exacte à l'écoute).")

    extra_img_notes = st.text_input(
        "Consigne spécifique pour ce spot (optionnel)",
        placeholder="Ex. Utiliser CLIENT_IMG_02 comme référence produit principale, zéro texte sur les plans humains...",
        key=f"extra_img_{spot_id_4}",
    )

    if st.button("🎧 Écouter l'audio & générer les Prompts Images Ingrédients 9:16 (#4)", type="primary", use_container_width=True):
        if not active_profile:
            st.error("Configure un compte API Google AI Studio (Gemini) dans la barre latérale.")
        elif active_profile["provider"] != "Google AI Studio (Gemini)":
            st.error("Pour écouter directement ton fichier MP3, sélectionne un profil 'Google AI Studio (Gemini)' dans la barre latérale.")
        elif audio_bytes is None:
            st.warning("Importe d'abord le fichier audio MP3/WAV de ce spot.")
        else:
            duree_info = f"Durée mesurée du fichier : {spot4['audio_duree_sec']} secondes." if spot4.get("audio_duree_sec") else "Mesure la durée exacte à l'écoute."
            p4 = f"""Écoute attentivement l'audio publicitaire joint et mesure sa durée exacte ainsi que les timecodes réels de chaque phrase (indique aussi si un silence résiduel ou son parasite en fin de piste Suno doit être coupé dans CapCut).
{duree_info}

BRIEF CLIENT :
{build_brief_summary(project)}

SPOT EN COURS :
- Identifiant : {spot4['code']} — {spot4['angle']} ({spot4['funnel']})
- Style visuel imposé : {spot4['style']}
- Sous-persona / moment de vie : {spot4.get('persona_specifique') or 'Définir un profil clair et distinct'}
- Décor principal prévu : {spot4.get('decor_specifique') or 'Définir un décor authentique propre au secteur'}
- Style d'End-Card : {spot4['end_card']}
- Afficher prix / offre directe : {'OUI' if spot4.get('afficher_prix') else 'NON'}
- Script verrouillé :
{spot4.get('script_poli') or spot4.get('script_brut') or '[Écouter directement l’audio]'}

AUDIT DES VRAIES IMAGES CLIENT DISPONIBLES :
{project.get('images_audit') or 'Aucune photo client auditée.'}

{build_other_spots_context(project, spot_id_4)}

CONSIGNE ADDITIONNELLE : {extra_img_notes or 'Aucune'}

MISSION :
1. Tableau de DÉCOUPAGE AUDIO EXACT : Scène | Timecode réel (ex. 0:00.0 – 0:03.2) | Durée entière Google Flow (3 s à 10 s, avec 0,5–1 s de tampon coupe sèche) | Phrase prononcée | Image Ingrédient associée.
2. Vérifie que le VRAI PRODUIT du client (ou sa preuve tangible issue des images client) apparaît clairement dans ce spot, et qu'il y a un Hook visuel fort dès 0:00.
3. Rédige UNIQUEMENT les prompts d'IMAGES INGRÉDIENTS en anglais (format vertical 9:16), prêts à copier dans LM Arena (Modèle Max), en respectant strictement la nomenclature : INGRÉDIENT_00_Hook.png, INGRÉDIENT_01_..., jusqu'à INGRÉDIENT_XX_EndCard.png.
4. Précise pour chaque image les références à joindre (ex. photo produit CLIENT_IMG_01, logo officiel, ou INGRÉDIENT_01 comme base de INGRÉDIENT_02 pour la continuité absolue).
5. Applique strictement le Filtre Anti-Failles (Sony FX3, lumière vivante, zéro rendu plastique, zéro code hexadécimal, 1 seul univers/produit par image).
Ne génère pas encore les prompts vidéo."""
            try:
                with st.spinner("Écoute de l'audio & création des prompts Images Ingrédients 9:16..."):
                    res, elapsed = call_ai(
                        active_profile,
                        selected_model,
                        project["system_memory"],
                        p4,
                        audio=(audio_file.name, audio_bytes, guess_mime_type(audio_file.name, "audio/mpeg")),
                        temperature=0.6,
                    )
                spot4["prompts_images"] = res
                spot4["last_provider_info"] = f"{active_profile['name']} • {selected_model} ({elapsed} s)"
                log_benchmark(project, f"Audio → Images #4 ({spot4['code']})", active_profile["name"], selected_model, elapsed)
                save_project_to_disk(project)
                st.success(f"Découpage audio & prompts images générés en {elapsed} s ({active_profile['name']} • {selected_model}).")
            except Exception as e:
                st.error(f"Erreur : {e}")

    spot4["prompts_images"] = st.text_area(
        f"Découpage & Prompts Images Ingrédients 9:16 ({spot4['code']})",
        value=spot4.get("prompts_images", ""),
        height=420,
        key=f"pimg_{spot_id_4}",
    )


# ------------------------------------------------------------------------------
# ONGLET 5 : PROMPTS VIDÉO FLOW / VIDS + GUIDE CAPCUT + AD COPY
# ------------------------------------------------------------------------------
with tab5:
    st.header("5. Prompts Vidéo (Flow Omni 2.1 / Vids), Guide CapCut & Textes Pub")

    nb = project["brief"].get("nb_spots", 5)
    spot_labels_5 = {item["id"]: f"{project['spots'][item['id']]['code']} — {project['spots'][item['id']]['angle']}" for item in DEFAULT_ANGLES[:nb]}
    spot_id_5 = st.selectbox(
        "Spot concerné",
        options=list(spot_labels_5.keys()),
        format_func=lambda k: spot_labels_5[k],
        key="tab5_spot_selector",
    )
    spot5 = project["spots"][spot_id_5]

    c_v1, c_v2 = st.columns(2)
    target_engine = c_v1.radio(
        "Générateur vidéo cible",
        ["Google Flow (Omni 2.1 — 3 s à 10 s)", "Google Vids (3 s à 7 s par Start Frame)"],
        horizontal=True,
        key=f"eng_{spot_id_5}",
    )
    use_motion = c_v2.checkbox(
        "Activer Motion Design & Pictogrammes lumineux (scroll, œil, bulle WhatsApp, coche, onde sonore)",
        value=bool(spot5.get("motion", True)),
        key=f"mot5_{spot_id_5}",
    )

    col_btn1, col_btn2 = st.columns(2)
    if col_btn1.button("🎬 Générer tous les Prompts Vidéo + Guide CapCut (#5)", type="primary", use_container_width=True):
        if not active_profile:
            st.error("Configure un compte API dans la barre latérale.")
        elif not spot5.get("prompts_images", "").strip():
            st.warning("Génère d'abord le découpage et les Images Ingrédients à l'Onglet 4.")
        else:
            motion_directive = (
                "OUI — intégrer des pictogrammes géométriques minimalistes lumineux et effets discrets (flèche scroll, pause, œil, bulle WhatsApp, coche validée, anneaux chrono, ondes sonores) en cohérence avec le style."
                if use_motion
                else "NON — pur cinéma réaliste sans icônes ni pictogrammes."
            )
            p5 = f"""Toutes les Images Ingrédients de {spot5['code']} sont générées et validées.
Rédige maintenant TOUS les prompts vidéo en anglais pour : {target_engine}, en utilisant chaque Image Ingrédient comme image de départ (Start Frame).

CONTEXTE DU SPOT :
- Marque & Secteur : {project['brief'].get('marque')} ({project['brief'].get('secteur')})
- Angle : {spot5['angle']} ({spot5['funnel']})
- Style : {spot5['style']}
- Option Motion Design & Pictogrammes : {motion_directive}

DÉCOUPAGE & IMAGES INGRÉDIENTS VALIDÉS :
{spot5['prompts_images']}

EXIGENCES OBLIGATOIRES :
1. 1 clip dédié par Image Ingrédient (durée entière exacte avec 0,5 à 1 s de tampon pour coupes sèches CapCut).
2. Prompts riches et cinématiques (~100–160 mots chacun) : distance caméra, optique Sony FX3, éclairage, posture ancrée, mouvement caméra 1 direction ou speed-ramp/snap punch-in dynamique calé sur le rythme.
3. Filtre Anti-Failles strict sur CHAQUE clip :
   - 1 seule action physique simple et ancrée (zéro double geste de mains complexe).
   - Sur tout plan humain silencieux : "mouth strictly closed, zero speaking, zero lip movement" + émotion verrouillée jusqu'à la dernière image.
   - Sur textes, chiffres 3D, écrans et End-Card : "strictly preserve exact spelling, logo geometry, and digits unchanged with zero morphing".
   - Zéro code hexadécimal (#...), zéro "whoosh / swoosh / slash / pop".
   - Termine CHAQUE prompt vidéo par : "Pure clean silence; strictly zero speech, zero voices, zero sighs, zero notification dings, zero loud whooshes, zero swoosh, zero music."
4. Termine par le GUIDE EXACT DES COUPES CAPCUT (timeline coupe par coupe, coupe éventuelle du silence de fin Suno, speed-ramps recommandés, règle sous-titres désactivés sur l'End-Card)."""

            try:
                with st.spinner("Génération des prompts vidéo & du guide CapCut..."):
                    res, elapsed = call_ai(
                        active_profile,
                        selected_model,
                        project["system_memory"],
                        p5,
                        temperature=0.6,
                    )
                spot5["prompts_video"] = res
                log_benchmark(project, f"Prompts Vidéo #5 ({spot5['code']})", active_profile["name"], selected_model, elapsed)
                save_project_to_disk(project)
                st.success(f"Prompts vidéo générés en {elapsed} s ({active_profile['name']} • {selected_model}).")
            except Exception as e:
                st.error(f"Erreur : {e}")

    if col_btn2.button("📣 Générer Textes Pub (Facebook Ads + TikTok)", use_container_width=True):
        if not active_profile:
            st.error("Configure un compte API dans la barre latérale.")
        else:
            p_copy = f"""Rédige les textes publicitaires prêts à copier-coller pour accompagner la vidéo {spot5['code']} ({spot5['angle']} — {spot5['funnel']}).

BRIEF :
{build_brief_summary(project)}

SCRIPT DE LA VIDÉO :
{spot5.get('script_poli') or spot5.get('script_brut') or '[Selon le brief]'}

RÈGLES (Junior MonKoun + Andromeda 2.0 + ORBINOV) :
1. **Facebook Ads** :
   - Texte principal clair, sobre, ni trop court ni trop long (4 à 6 lignes max), 100 % aligné sur l'angle de ce spot.
   - Inclure le numéro WhatsApp / contact directement dans la description (pas de lien brut moche si non demandé).
   - 1 Titre accrocheur court (max 40 caractères) + 1 Description courte.
   - 1 Commentaire épinglé rassurant (preuve / info pratique / CTA).
2. **TikTok / Reels** :
   - Légende courte et percutante (2–3 lignes) + 5 hashtags ciblés locaux et sectoriels.
Respect strict des règles Meta Ads."""
            try:
                with st.spinner("Rédaction des textes publicitaires..."):
                    res, elapsed = call_ai(active_profile, selected_model, project["system_memory"], p_copy, temperature=0.7)
                spot5["ad_copy"] = res
                log_benchmark(project, f"Ad Copy ({spot5['code']})", active_profile["name"], selected_model, elapsed)
                save_project_to_disk(project)
                st.success(f"Textes publicitaires générés en {elapsed} s.")
            except Exception as e:
                st.error(f"Erreur : {e}")

    spot5["prompts_video"] = st.text_area(
        f"Prompts Vidéo & Guide CapCut ({spot5['code']})",
        value=spot5.get("prompts_video", ""),
        height=380,
        key=f"pvid_{spot_id_5}",
    )

    if spot5.get("ad_copy"):
        spot5["ad_copy"] = st.text_area(
            f"Textes Publicitaires Facebook & TikTok ({spot5['code']})",
            value=spot5.get("ad_copy", ""),
            height=220,
            key=f"adcp_{spot_id_5}",
        )


# ------------------------------------------------------------------------------
# ONGLET 6 : CHECKLIST, COMPARATEUR DE COMPTES, MÉMOIRE ÉDITABLE & EXPORT
# ------------------------------------------------------------------------------
with tab6:
    st.header("6. Checklist Avant Publication, Comparateur de Comptes & Export")

    col_chk, col_exp = st.columns([3, 2])
    with col_chk:
        st.subheader("✅ Filtre Anti-Failles avant sponsorisation (7 points)")
        checked_count = 0
        for i, label in enumerate(CHECKLIST_ITEMS):
            val = st.checkbox(label, value=project["checklist"].get(str(i), False), key=f"chk_{i}")
            project["checklist"][str(i)] = val
            if val:
                checked_count += 1
        st.progress(checked_count / len(CHECKLIST_ITEMS))
        st.caption(f"Validation : **{checked_count} / {len(CHECKLIST_ITEMS)}** points contrôlés.")

    with col_exp:
        st.subheader("📦 Export complet de la campagne")
        md_content = build_full_campaign_markdown(project)
        fname = f"campagne_{slugify(project['brief'].get('marque') or 'client')}.md"
        st.download_button(
            "⬇️ Télécharger toute la campagne (.md)",
            data=md_content.encode("utf-8"),
            file_name=fname,
            mime="text/markdown",
            use_container_width=True,
        )
        if st.button("💾 Sauvegarder le dossier projet (.json)", use_container_width=True):
            saved_name = save_project_to_disk(project)
            st.success(f"Dossier sauvegardé : `{saved_name}.json`")

    st.divider()
    st.subheader("⏱️ Journal comparatif de tes comptes & modèles (pour tes tests apprenants)")
    logs = project.get("benchmark_logs", [])
    if logs:
        st.dataframe(logs, use_container_width=True)
    else:
        st.caption("Lance quelques générations avec tes différents comptes (barre latérale) pour voir ici les temps de réponse et comparer les modèles.")

    st.divider()
    st.subheader("🧠 Mémoire Système & Règles Agence (éditable)")
    project["system_memory"] = st.text_area(
        "Tu peux ajuster ou enrichir ici tes règles globales sans modifier le code",
        value=project.get("system_memory", DEFAULT_SYSTEM_MEMORY),
        height=260,
    )
    if st.button("↩️ Réinitialiser la mémoire par défaut"):
        project["system_memory"] = DEFAULT_SYSTEM_MEMORY
        save_project_to_disk(project)
        st.rerun()