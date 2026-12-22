# -*- coding: utf-8 -*-
"""
==============================================================================
ORBINOV AD STUDIO V3 — MODE "PONT GRATUIT" (Épuré & Calibré Gemini 2026)
==============================================================================
ARCHITECTURE (100 % gratuite, zéro machine puissante) :

  [TON APP STREAMLIT] = Chef de chantier (mémoire projet + chronologie)
        │
        ├─► GEMINI (clé API Google AI Studio GRATUITE — 1 ou plusieurs comptes)
        │     Rôle : structurer le brief, AUDITER les photos (vision),
        │            ÉCOUTER les MP3 (durée + timecodes), convertir en JSON.
        │
        └─► LMARENA (site web gratuit lmarena.ai — modèle Max)
              Rôle : DIRECTEUR CRÉATIF (scripts, pack audio, images 9:16, vidéo).
              Workflow : COPIER le Master-Prompt → COLLER dans LMArena
              → COPIER la réponse → COLLER dans l'App → MÉMORISER.
==============================================================================
"""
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
    page_title="ORBINOV Ad Studio V3 — Pont Gratuit",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
PROFILES_FILE = BASE_DIR / "orbinov_api_profiles.json"

# Modèles Gemini Free Tier actuels (Google AI Studio — fin 2026)
# Le bouton "Tester & lister les modèles" actualise automatiquement cette liste.
DEFAULT_GEMINI_MODELS = [
    "gemini-4-hydrogen",
    "gemini-3.8-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash",
]

# Mots-clés des modèles non compatibles avec generateContent texte/vision/audio
EXCLUDED_MODEL_KEYWORDS = (
    "embedding", "imagen", "veo", "tts", "live", "transcribe",
    "image", "aqa", "nano-banana", "robotics", "computer-use",
)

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
    {"id": "spot_1", "code": "Spot 1", "angle": "Problème / Choc Stop-Scroll", "funnel": "TOFU (Découverte)", "style": STYLES_VISUELS[5], "voix": "Masculine grave, posée et dynamique", "motion": True, "end_card": END_CARDS[0], "afficher_prix": False},
    {"id": "spot_2", "code": "Spot 2", "angle": "Transformation / Avant-Après", "funnel": "TOFU → Désir", "style": STYLES_VISUELS[0], "voix": "Féminine vive, chaleureuse et assurée", "motion": False, "end_card": END_CARDS[2], "afficher_prix": False},
    {"id": "spot_3", "code": "Spot 3", "angle": "Preuve Sociale & Crédibilité", "funnel": "MOFU (Considération)", "style": STYLES_VISUELS[1], "voix": "Masculine naturelle, crédible et terrain", "motion": False, "end_card": END_CARDS[1], "afficher_prix": False},
    {"id": "spot_4", "code": "Spot 4", "angle": "Levée d'Objection (« Même si... »)", "funnel": "MOFU (Considération)", "style": STYLES_VISUELS[4], "voix": "Féminine rassurante, claire et directe", "motion": True, "end_card": END_CARDS[1], "afficher_prix": False},
    {"id": "spot_5", "code": "Spot 5", "angle": "Coût d'Opportunité / Effet Miroir", "funnel": "Désir / Urgence", "style": STYLES_VISUELS[3], "voix": "Masculine incisive et rythmée", "motion": True, "end_card": END_CARDS[0], "afficher_prix": False},
    {"id": "spot_6", "code": "Spot 6", "angle": "Offre Irrésistible & Action Directe", "funnel": "BOFU (Conversion)", "style": STYLES_VISUELS[2], "voix": "Féminine dynamique et orientée action", "motion": True, "end_card": END_CARDS[1], "afficher_prix": True},
]

DEFAULT_SYSTEM_MEMORY = """RÈGLES SYSTÈME NON NÉGOCIABLES (MÉTHODE ORBINOV + ANDROMEDA 2.0 + JUNIOR MONKOUN) :
1. DIRECTEUR CRÉATIF PROACTIF :
- Ne recopie jamais les infos brutes : élève le niveau stratégique, identifie la vraie douleur psychologique et propose les meilleurs choix créatifs adaptés au secteur.
2. LOGIQUE META ANDROMEDA 2.0 (DIVERSIFICATION RÉELLE) :
- La créative EST le ciblage : l'algorithme lit l'image, le visage, le décor, le texte et le son.
- Deux pubs avec le même visage, le même décor ou le même message comptent comme UNE SEULE idée.
- Chaque spot DOIT porter un trio distinct : 1 sous-persona/moment de vie + 1 visage/profil différent + 1 situation/décor différent.
- Signal clair dès 0:00 : on comprend immédiatement pour qui c'est et quel problème/désir est traité.
3. RÈGLE PRODUIT & CONVERSION :
- Le vrai produit du client (ou sa preuve visuelle tangible) apparaît clairement dans TOUTES les créatives.
- Structure 4 temps (25–30 s, 55–75 mots) : Stop-Scroll (0–2 s) → Tension/Problème (2–9 s) → Basculement & Preuve Visuelle (9–19 s) → Conversion simple (19–30 s).
- Bannir les clichés : « Dans un monde où... », « Ne cherchez plus », « Découvrez la révolution », « Mais ce n'est pas tout », « N'attendez plus », « Votre partenaire de confiance », « Votre satisfaction, notre priorité ».
- Conformité stricte Meta Ads (zéro accusation personnelle agressive, zéro promesse médicale exagérée).
4. FILTRE ANTI-FAILLES VISUEL & AUDIO (IMAGES 9:16 & VIDÉO FLOW / VIDS) :
- Réalisme optique Sony FX3, lumière naturelle vivante, textures de peau réelles. Bannir : « 8K, unreal engine, octane render », rendu plastique IA.
- ZÉRO code couleur hexadécimal (#...) dans les prompts : décrire les couleurs en anglais naturel.
- Projection locale crédible adaptée au pays/ville de la cible.
- 1 seule action physique simple par clip (mains et poignets bien dans le cadre).
- Sur tout plan humain silencieux : "mouth strictly closed, zero speaking, zero lip movement".
- Sur textes, chiffres 3D, écrans et End-Card : "strictly preserve exact spelling, logo geometry, and digits unchanged with zero morphing".
- Durées en secondes entières : 3–10 s pour Google Flow, 3–7 s par Start Frame dans Google Vids.
- Zéro bruit « whoosh », « swoosh », « slash », « pop ».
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
        PROFILES_FILE.write_text(json.dumps(profiles, ensure_ascii=False, indent=2), encoding="utf-8")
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
            "audio_analysis": "",
            "prompts_images": "",
            "prompts_video": "",
        }
    return {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "raw_input": "",
        "ai_diagnosis": "",
        "brief": {
            "marque": "", "secteur": "", "produit": "", "cible": "",
            "localisation": "Cameroun / Afrique francophone",
            "probleme": "", "offre_prix": "", "cta": "", "coordonnees": "",
            "couleurs_matieres": "", "nb_spots": 5,
        },
        "images_audit": "",
        "images_list": [],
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
        ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp",
        ".mp3": "audio/mpeg", ".wav": "audio/wav", ".m4a": "audio/mp4", ".ogg": "audio/ogg",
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


def strip_code_fences(text: str) -> str:
    t = text.strip()
    t = re.sub(r"^```[a-zA-Z]*\s*", "", t)
    t = re.sub(r"\s*```$", "", t)
    return t.strip()


def format_gemini_error(err: Exception) -> str:
    msg = str(err)
    low = msg.lower()
    if "429" in msg or "quota" in low or "resource_exhausted" in low:
        return "Quota gratuit atteint (erreur 429). Attends 1 minute, change de modèle (ex. gemini-3.6-flash) ou bascule sur ton 2e compte Gemini dans la barre latérale."
    if "404" in msg or "not found" in low:
        return f"Modèle introuvable sur cette clé ({msg}). Clique sur « 🔍 Tester & lister les modèles » dans la barre latérale pour charger les modèles exacts de ton compte."
    if "401" in msg or "403" in msg or "api_key" in low or "invalid" in low:
        return "Clé API refusée ou invalide. Vérifie que tu as bien copié toute la clé AIza... depuis aistudio.google.com."
    return f"Erreur Gemini : {msg}"


# ==============================================================================
# GEMINI GRATUIT — AUDIT VISUEL, ÉCOUTE AUDIO & STRUCTURATION JSON
# ==============================================================================
def list_gemini_models(api_key: str) -> Tuple[List[str], str]:
    if not api_key.strip():
        return [], "Ajoute d'abord ta clé API."
    start = time.time()
    try:
        from google import genai

        client = genai.Client(api_key=api_key.strip())
        models = []
        for m in client.models.list():
            name = getattr(m, "name", "") or ""
            if name.startswith("models/"):
                name = name.replace("models/", "", 1)
            low = name.lower()
            if not name or "gemini" not in low:
                continue
            if any(bad in low for bad in EXCLUDED_MODEL_KEYWORDS):
                continue
            # Vérifie que generateContent est supporté si l'attribut est exposé
            actions = getattr(m, "supported_actions", None) or getattr(m, "supported_generation_methods", None)
            if actions and not any("generatecontent" in str(a).lower() for a in actions):
                continue
            models.append(name)

        models = sorted(list(dict.fromkeys(models)), reverse=True)
        # Remonte en tête les modèles Free Tier 2026 les plus fiables s'ils sont présents
        priority = [m for m in DEFAULT_GEMINI_MODELS if m in models]
        others = [m for m in models if m not in priority]
        ordered = priority + others
        elapsed = round(time.time() - start, 2)
        return ordered or DEFAULT_GEMINI_MODELS, f"OK en {elapsed} s ({len(ordered)} modèles multimodaux prêts)."
    except Exception as e:
        return [], format_gemini_error(e)


def call_gemini(
    api_key: str,
    model: str,
    system_instruction: str,
    user_prompt: str,
    images: Optional[List[Tuple[str, bytes, str]]] = None,
    audio: Optional[Tuple[str, bytes, str]] = None,
    temperature: float = 0.7,
    expect_json: bool = False,
) -> Tuple[str, float]:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key.strip())
    contents: List[Any] = [user_prompt]
    if images:
        for fname, img_bytes, mime in images:
            contents.append(f"[IMAGE CLIENT : {fname}]")
            contents.append(types.Part.from_bytes(data=img_bytes, mime_type=mime))
    if audio:
        fname, aud_bytes, mime = audio
        contents.append(f"[FICHIER AUDIO : {fname}]")
        contents.append(types.Part.from_bytes(data=aud_bytes, mime_type=mime))

    cfg_kwargs: Dict[str, Any] = {
        "system_instruction": system_instruction,
        "temperature": temperature,
    }
    if expect_json:
        cfg_kwargs["response_mime_type"] = "application/json"

    t0 = time.time()
    response = client.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(**cfg_kwargs),
    )
    return (response.text or "").strip(), round(time.time() - t0, 2)


def log_benchmark(project: Dict[str, Any], step: str, account: str, model: str, elapsed: float) -> None:
    project.setdefault("benchmark_logs", []).insert(
        0,
        {
            "heure": datetime.now().strftime("%H:%M:%S"),
            "etape": step,
            "compte": account,
            "modele": model,
            "duree_sec": elapsed,
        },
    )
    project["benchmark_logs"] = project["benchmark_logs"][:30]


# ==============================================================================
# CONSTRUCTEURS DE CONTEXTE & MASTER-PROMPTS LMARENA
# ==============================================================================
def build_brief_summary(project: Dict[str, Any]) -> str:
    b = project["brief"]
    return "\n".join([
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
    ])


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


def with_rules(project: Dict[str, Any], body: str) -> str:
    return f"""{project.get('system_memory', DEFAULT_SYSTEM_MEMORY)}

════════════════════════════════════════════════════════
🎯 MISSION DU MOMENT (respecte TOUTES les règles ci-dessus)
════════════════════════════════════════════════════════
{body}"""


def build_master_prompt_1(project: Dict[str, Any]) -> str:
    nb = project["brief"].get("nb_spots", 5)
    styles_txt = "\n".join(f"- {s}" for s in STYLES_VISUELS)
    endcards_txt = "\n".join(f"- {e}" for e in END_CARDS)
    audit = project.get("images_audit", "").strip()
    audit_part = (
        f"AUDIT DES VRAIES PHOTOS CLIENT (tiens-en compte pour les décors et le produit) :\n{audit[:2500]}"
        if audit else
        "AUCUNE PHOTO CLIENT fournie : indique dans le diagnostic quelles photos précises demander au client."
    )
    raw = project.get("raw_input", "").strip()
    raw_part = f"\nINFOS BRUTES D'ORIGINE :\n{raw[:2000]}\n" if raw else ""
    body = f"""Tu es un Directeur Créatif & Stratège Meta Ads (Andromeda 2.0) spécialisé en spots vidéo 25–30 s ultra-vendeurs.

BRIEF PRO STRUCTURÉ :
{build_brief_summary(project)}
{raw_part}
{audit_part}

STYLES VISUELS AUTORISÉS (1 style DIFFÉRENT par spot, adapté au secteur) :
{styles_txt}

END-CARDS AUTORISÉES :
{endcards_txt}

TÂCHE : conçois {nb} spots radicalement distincts (Andromeda 2.0) et retourne UNIQUEMENT un objet JSON valide :
{{
  "diagnostic_strategique": "3 à 5 points concrets : levier psychologique n°1, améliorations de l'offre, pièges à éviter.",
  "brief": {{
    "marque": "...", "secteur": "...", "produit": "...", "cible": "...",
    "localisation": "...", "probleme": "...", "offre_prix": "...",
    "cta": "...", "coordonnees": "...", "couleurs_matieres": "..."
  }},
  "spots": [
    {{
      "id": "spot_1",
      "angle": "Nom précis de l'angle marketing",
      "funnel": "TOFU (Découverte) / MOFU (Considération) / BOFU (Conversion)",
      "persona_specifique": "Sous-persona & moment de vie précis (DIFFÉRENT des autres spots)",
      "decor_specifique": "Décor principal & visage/profil concret (DIFFÉRENT des autres spots)",
      "style": "Un des styles autorisés",
      "voix": "Masculine ou Féminine + tonalité précise (alterner H/F entre spots)",
      "motion": true,
      "end_card": "Une des End-Cards autorisées",
      "afficher_prix": false,
      "pourquoi_ca_vend": "1 phrase : pourquoi cet angle capte une poche d'audience différente",
      "script_brut": "Script complet 55–75 mots (25–30 s), structure 4 temps, Hook choc dès 0:00, zéro cliché, CTA exact à la fin."
    }}
  ]
}}
IMPORTANT : exactement {nb} objets dans "spots" (id "spot_1" à "spot_{nb}", le dernier peut afficher le prix). JSON UNIQUEMENT, aucun texte autour."""
    return with_rules(project, body)


def build_master_prompt_improve_script(project: Dict[str, Any], sp: Dict[str, Any]) -> str:
    body = f"""Tu es copywriter Meta Ads senior spécialisé Afrique francophone.

CONTEXTE CAMPAGNE :
{build_brief_summary(project)}

SCRIPT V1 À AMÉLIORER ({sp['code']} — {sp['angle']}) :
{sp['script_brut']}

TÂCHE :
1) CRITIQUE la V1 en 3 points courts (clichés restants, force du Hook 0:00, rythme).
2) RÉÉCRIS une V2 de 55–75 mots : plus locale ({project['brief'].get('localisation')}), Hook plus choc dès 0:00, langage humain naturel, zéro cliché interdit, CTA exact à la fin.

FORMAT STRICT :
CRITIQUE:
- point 1
- point 2
- point 3
SCRIPT_V2:
(le script V2 complet ici, rien d'autre après)"""
    return with_rules(project, body)


def build_master_prompt_2(project: Dict[str, Any], sp: Dict[str, Any]) -> str:
    body = f"""À partir du script publicitaire ci-dessous, prépare en UNE seule fois les 3 livrables audio prêts à copier-coller.

SCRIPT SOURCE ({sp['code']} — {sp['angle']}) :
{sp['script_brut']}

CONTEXTE :
- Marque : {project['brief'].get('marque') or '[MARQUE]'}
- Secteur : {project['brief'].get('secteur') or 'Commercial'}
- Voix : {sp['voix']}
- Style visuel : {sp['style']}

RETOURNE UNIQUEMENT un JSON valide avec ces 3 clés :
{{
  "script_poli": "Version finale polie pour voix off (25–30 s, zéro mot inutile, micro-pauses '...' et '—' avant les mots psychologiques clés, écriture phonétique si besoin ex. 'Wat-Sap').",
  "pack_suno": "Pack Suno Pro complet avec 3 blocs séparés :\\n1. LYRICS (4 sections balisées en anglais : [Intro - Spoken Word, crisp driving tactile pulse, razor-sharp diction, voice strictly upfront], [Part 1 - Spoken Word, sharp micro-pause then energetic warm lift, psychological emphasis], [Part 2 - Spoken Word, confident driving string lift, crystal-clear authoritative articulation], [Outro - Spoken Word, clean focused drop for total vocal clarity, crisp final chord resolve], [Clean fade], [End] en gardant exactement le script poli)\\n2. STYLE (en anglais, 110–118 BPM dynamique adapté au secteur, voix au premier plan)\\n3. EXCLUDE STYLES (en anglais : slow, slow tempo, sleepy, sluggish, ballad, ambient drone, singing, sung vocals, chorus, choir, rap, auto-tune, robotic voice, loud music, overpowering instrumental, heavy drums, whoosh, swoosh, pop, heavy reverb, slurred speech, mumbled words, swallowed syllables, rushed diction, monotone).",
  "pack_flow_music": "Prompt en anglais pour Google Flow Music (strictement instrumental, 115 BPM dynamique adapté au secteur, zéro voix, zéro whoosh, résolution propre sur les 5 dernières secondes)."
}}"""
    return with_rules(project, body)


def build_audio_listen_prompt(project: Dict[str, Any], sp: Dict[str, Any]) -> str:
    script = sp.get("script_poli") or sp.get("script_brut") or "[inconnu — transcris ce que tu entends]"
    duree_info = (
        f"- Durée exacte mesurée du fichier : {sp['audio_duree_sec']} secondes (respecte impérativement cette borne totale)."
        if sp.get("audio_duree_sec")
        else "- Mesure la durée totale exacte à l'écoute."
    )
    return f"""Écoute attentivement ce fichier audio publicitaire et produis son découpage technique EXACT.

CONTEXTE :
- Spot : {sp['code']} — {sp['angle']} pour {project['brief'].get('marque') or '[MARQUE]'}
{duree_info}
- Script prévu : {script}

PRODUIS UNIQUEMENT un tableau Markdown :
| Scène | Timecode début–fin | Durée Flow entière (3–10 s) | Texte parlé entendu | Intention visuelle suggérée |

RÈGLES :
- Découpe par phrases naturelles : chaque scène en secondes entières entre 3 s et 10 s (avec 0,5–1 s de tampon pour coupe sèche CapCut).
- Signale TOUT silence résiduel ou coup de basse en fin de piste à couper dans CapCut (fréquent avec Suno).
- Termine par une ligne exacte : DURÉE TOTALE: XX.X s | SILENCE FIN À COUPER: X.X s"""


def build_master_prompt_3(project: Dict[str, Any], sp: Dict[str, Any], sid: str) -> str:
    body = f"""Tu es Directeur Artistique photo spécialisé Meta Ads 9:16.

CONTEXTE CAMPAGNE :
{build_brief_summary(project)}

SPOT EN COURS : {sp['code']} — {sp['angle']} ({sp['funnel']})
- Style visuel imposé : {sp['style']}
- Persona : {sp.get('persona_specifique') or 'Défini dans le brief'}
- Décor : {sp.get('decor_specifique') or 'Propre au secteur'}
- End-Card : {sp['end_card']}
- Script : {sp.get('script_poli') or sp.get('script_brut')}

DÉCOUPAGE AUDIO RÉEL (mesuré à l'écoute du fichier MP3 — RESPECTE STRICTEMENT les scènes et durées) :
{sp.get('audio_analysis') or '[Non fourni — découpe le script en scènes de 3–10 s]'}

AUDIT DES VRAIES PHOTOS CLIENT :
{project.get('images_audit') or 'Aucune photo client fournie.'}

{build_other_spots_context(project, sid)}

TÂCHE : Rédige UNIQUEMENT les prompts d'IMAGES INGRÉDIENTS en ANGLAIS, format vertical 9:16, prêts à coller dans LM Arena (Modèle Max) :
1. UNE image par scène du découpage audio + 1 image End-Card finale.
2. Nomenclature exacte : INGRÉDIENT_00_Hook.png, INGRÉDIENT_01_....png ... INGRÉDIENT_XX_EndCard.png
3. Réalisme optique Sony FX3, lumière naturelle vivante, textures de peau réelles, zéro rendu plastique IA.
4. ZÉRO code couleur hexadécimal : décris les couleurs en mots anglais naturels.
5. Le VRAI PRODUIT du client (ou sa preuve visuelle tangible) doit apparaître clairement.
6. Personnage, décor et tenues cohérents avec la localisation ({project['brief'].get('localisation')}).
7. 1 seul univers/produit par image, 1 action simple, mains bien dans le cadre.
8. Précise les références de continuité à joindre (photo client CLIENT_IMG_XX, logo officiel ou image précédente)."""
    return with_rules(project, body)


def build_master_prompt_4(project: Dict[str, Any], sp: Dict[str, Any], target_engine: str, use_motion: bool) -> str:
    motion_str = (
        "OUI — pictogrammes minimalistes lumineux (scroll, œil, WhatsApp, coche, chrono, onde sonore)"
        if use_motion else "NON — pur cinéma réaliste sans icônes"
    )
    durees = "3 s à 10 s par clip" if "Flow" in target_engine else "3 s à 7 s par Start Frame"
    body = f"""Tu es Réalisateur vidéo + Monteur CapCut + Media Buyer Meta Ads.

CONTEXTE :
{build_brief_summary(project)}
Spot : {sp['code']} — {sp['angle']} ({sp['funnel']}) | Style : {sp['style']}
Moteur vidéo cible : {target_engine} (durées {durees})
Motion Design : {motion_str}

IMAGES INGRÉDIENTS VALIDÉES :
{sp.get('prompts_images')}

DÉCOUPAGE AUDIO :
{sp.get('audio_analysis') or '[Voir script ci-dessous]'}
Script : {sp.get('script_poli') or sp.get('script_brut')}

PRODUIS une réponse structurée en 3 PARTIES :

PARTIE 1 — PROMPTS VIDÉO (en ANGLAIS, 100–160 mots chacun) : 1 prompt par image ingrédient (Start Frame) :
- 1 seule action physique simple et ancrée par clip (zéro double geste complexe)
- Sur tout plan humain silencieux : "mouth strictly closed, zero speaking, zero lip movement"
- Sur textes/chiffres/logos : "strictly preserve exact spelling, logo geometry, and digits unchanged with zero morphing"
- Zéro #hex, zéro whoosh
- Chaque prompt se termine EXACTEMENT par : "Pure clean silence; strictly zero speech, zero voices, zero sighs, zero notification dings, zero loud whooshes, zero swoosh, zero music."

PARTIE 2 — GUIDE EXACT DES COUPES CAPCUT : coupes sèches au timecode, coupe du silence de fin, speed-ramps, sous-titres coupés sur l'End-Card, zones de sécurité 9:16.

PARTIE 3 — TEXTES PUBLICITAIRES prêts à copier-coller :
- Facebook Ads : texte principal (4–6 lignes, numéro WhatsApp direct dans le texte), 1 titre court, 1 description, 1 commentaire épinglé
- TikTok / Reels : légende courte + 5 hashtags ciblés"""
    return with_rules(project, body)


# ==============================================================================
# INGESTION & EXPORT
# ==============================================================================
def structure_with_gemini(raw_text: str, schema_desc: str, api_key: str, model: str) -> Tuple[Optional[Dict[str, Any]], float]:
    prompt = f"""Convertis le texte brut ci-dessous en JSON STRICT valide.
SCHÉMA ATTENDU :
{schema_desc}
RÈGLES : JSON uniquement, aucun texte autour, aucun markdown. Si une info manque, mets une chaîne vide.
TEXTE BRUT :
\"\"\"
{raw_text[:15000]}
\"\"\""""
    res, elapsed = call_gemini(
        api_key, model,
        "Tu es un convertisseur JSON strict et fiable.",
        prompt, temperature=0.1, expect_json=True,
    )
    return extract_json_object(res), elapsed


def try_fill_project_from_json(project: Dict[str, Any], parsed: Dict[str, Any]) -> int:
    if not isinstance(parsed, dict):
        return 0
    if parsed.get("diagnostic_strategique"):
        project["ai_diagnosis"] = str(parsed["diagnostic_strategique"])
    if isinstance(parsed.get("brief"), dict):
        for k, v in parsed["brief"].items():
            if k in project["brief"] and v is not None:
                project["brief"][k] = str(v)
    if parsed.get("audit_images"):
        project["images_audit"] = str(parsed["audit_images"])
    count = 0
    for idx, sp in enumerate(parsed.get("spots", [])[:6]):
        sid = f"spot_{idx+1}"
        if sid in project["spots"] and isinstance(sp, dict):
            target = project["spots"][sid]
            for fld in [
                "angle", "funnel", "persona_specifique", "decor_specifique",
                "style", "voix", "end_card", "pourquoi_ca_vend", "script_brut",
            ]:
                if sp.get(fld):
                    target[fld] = str(sp[fld])
            if "motion" in sp:
                target["motion"] = bool(sp["motion"])
            if "afficher_prix" in sp:
                target["afficher_prix"] = bool(sp["afficher_prix"])
            count += 1
    return count


def get_workflow_status(project: Dict[str, Any]) -> List[Tuple[str, bool]]:
    spots = project["spots"]
    any_spot = lambda field: any(spots[f"spot_{i}"].get(field) for i in range(1, 7))
    return [
        ("1. Brief structuré (Gemini)", bool(project["brief"].get("marque")) or bool(project.get("ai_diagnosis"))),
        ("2. Scripts créatifs (LMArena)", any_spot("script_brut")),
        ("3. Pack audio préparé (LMArena)", any_spot("pack_suno")),
        ("4. Audio écouté & découpé (Gemini)", any_spot("audio_analysis")),
        ("5. Prompts Images 9:16 (LMArena)", any_spot("prompts_images")),
        ("6. Prompts Vidéo + Ad Copy (LMArena)", any_spot("prompts_video")),
    ]


def build_full_campaign_markdown(project: Dict[str, Any]) -> str:
    b = project["brief"]
    out = [
        f"# Campagne Publicitaire — {b.get('marque') or 'Client'}",
        f"_Généré avec ORBINOV Ad Studio V3 (Pont Gratuit) le {datetime.now().strftime('%d/%m/%Y %H:%M')}_\n",
        "## 1. Brief Pro Structuré", build_brief_summary(project), "",
    ]
    if project.get("ai_diagnosis"):
        out += ["## 2. Recommandations Stratégiques", project["ai_diagnosis"], ""]
    if project.get("images_audit"):
        out += ["## 3. Audit du Lot d'Images Client", project["images_audit"], ""]
    nb = b.get("nb_spots", 5)
    for item in DEFAULT_ANGLES[:nb]:
        s = project["spots"][item["id"]]
        out += [
            f"## {s['code']} — {s['angle']} ({s['funnel']})",
            f"- **Persona** : {s.get('persona_specifique') or '—'}",
            f"- **Décor** : {s.get('decor_specifique') or '—'}",
            f"- **Style** : {s['style']} | **Voix** : {s['voix']} | **End-Card** : {s['end_card']}", "",
        ]
        for title, field in [
            ("Script", "script_brut"), ("Script poli (Voix-Off)", "script_poli"),
            ("Pack Suno Pro", "pack_suno"), ("Google Flow Music", "pack_flow_music"),
            ("Découpage Audio (timecodes)", "audio_analysis"),
            ("Prompts Images Ingrédients 9:16", "prompts_images"),
            ("Prompts Vidéo, Guide CapCut & Textes Pub", "prompts_video"),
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
if "mp_store" not in st.session_state:
    st.session_state.mp_store = {}
if "refresh_v" not in st.session_state:
    st.session_state.refresh_v = 0

# Applique un changement de compte en attente AVANT l'instanciation du selectbox (évite le crash Streamlit)
if "pending_profile_name" in st.session_state:
    st.session_state["active_profile_name"] = st.session_state.pop("pending_profile_name")

project = st.session_state.project
rv = st.session_state.refresh_v


# ==============================================================================
# BARRE LATÉRALE : CLÉS GEMINI + CHRONOLOGIE + SAUVEGARDE CLOUD
# ==============================================================================
with st.sidebar:
    st.title("🎬 ORBINOV Studio V3")
    st.caption("Mode **Pont Gratuit** • Gemini = vision/audio • LMArena = créatif")

    st.subheader("📍 Chronologie du Workflow")
    for label, done in get_workflow_status(project):
        st.markdown(f"{'✅' if done else '⬜'} {label}")

    st.divider()

    st.subheader("🔑 Clé Gemini (AI Studio — Gratuite)")
    st.caption("Crée ta clé sur **aistudio.google.com** → Get API Key.")

    profiles = st.session_state.api_profiles
    profile_names = [p["name"] for p in profiles]
    active_profile: Optional[Dict[str, str]] = None

    if profile_names:
        if st.session_state.get("active_profile_name") not in profile_names:
            st.session_state["active_profile_name"] = profile_names[0]
        selected_name = st.selectbox("Compte actif (bascule 1 clic)", options=profile_names, key="active_profile_name")
        active_profile = next((p for p in profiles if p["name"] == selected_name), None)
        if active_profile:
            k = active_profile["api_key"]
            masked = k[:6] + "..." + k[-4:] if len(k) > 10 else "****"
            st.success(f"✅ Actif : **{active_profile['name']}** (`{masked}`)")

    with st.expander("➕ Ajouter une clé Gemini", expanded=not bool(profile_names)):
        new_key = st.text_input("Colle ta clé API Google AI Studio", type="password", placeholder="AIza...", key="np_k")
        new_name = st.text_input("Nom du compte (optionnel)", placeholder="Ex. Compte 1 (Simple) / Compte 2 (Pro)", key="np_n")
        c1, c2 = st.columns(2)
        if c1.button("💾 Activer / Enregistrer", type="primary", use_container_width=True):
            if not new_key.strip():
                st.error("Colle d'abord ta clé API.")
            else:
                auto_name = new_name.strip() or f"Gemini #{len(profiles) + 1}"
                updated = [p for p in profiles if p["name"] != auto_name]
                updated.append({"name": auto_name, "api_key": new_key.strip()})
                st.session_state.api_profiles = updated
                save_api_profiles(updated)
                st.session_state["pending_profile_name"] = auto_name
                st.rerun()
        if active_profile and c2.button("🗑️ Supprimer actif", use_container_width=True):
            updated = [p for p in profiles if p["name"] != active_profile["name"]]
            st.session_state.api_profiles = updated
            save_api_profiles(updated)
            st.rerun()

    if active_profile:
        if st.button("🔍 Tester & lister les modèles", use_container_width=True):
            with st.spinner("Vérification de la clé Gemini..."):
                models_found, msg = list_gemini_models(active_profile["api_key"])
            if models_found:
                st.session_state.detected_models = models_found
                st.success(msg)
            else:
                st.error(msg)
        selected_model = st.selectbox(
            "Modèle Gemini actif",
            options=st.session_state.detected_models or DEFAULT_GEMINI_MODELS,
            index=0,
        )
        custom_model = st.text_input("ID modèle personnalisé (optionnel)", value="", placeholder="Ex. gemini-3.8-flash")
        if custom_model.strip():
            selected_model = custom_model.strip()
    else:
        selected_model = DEFAULT_GEMINI_MODELS[0]

    st.divider()

    st.subheader("☁️ Sauvegarde Projet")
    proj_json = json.dumps(project, ensure_ascii=False, indent=2).encode("utf-8")
    st.download_button(
        "⬇️ Sauvegarder le projet (.json)",
        data=proj_json,
        file_name=f"projet_{slugify(project['brief'].get('marque') or 'client')}.json",
        mime="application/json",
        use_container_width=True,
    )
    imported_json = st.file_uploader("⬆️ Reprendre un projet (.json)", type=["json"], key="import_proj_json")
    if imported_json is not None and st.button("📂 Charger ce fichier projet", use_container_width=True):
        try:
            loaded = json.loads(imported_json.getvalue().decode("utf-8"))
            base = create_empty_project()
            base.update(loaded)
            st.session_state.project = base
            st.session_state.mp_store = {}
            st.session_state.refresh_v += 1
            st.success("Projet restauré !")
            st.rerun()
        except Exception as e:
            st.error(f"Fichier invalide : {e}")
    if st.button("🆕 Nouveau projet vierge", use_container_width=True):
        st.session_state.project = create_empty_project()
        st.session_state.mp_store = {}
        st.session_state.refresh_v += 1
        st.rerun()


# ==============================================================================
# CORPS PRINCIPAL : 4 ONGLETS
# ==============================================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "1. 🧠 Brief → Scripts (LMArena)",
    "2. 🎙️ Studio Audio (Diction + Suno)",
    "3. 🎧 Audio → Images → Vidéo",
    "4. ✅ Checklist & Export",
])

# ------------------------------------------------------------------------------
# ONGLET 1 : BRIEF → MASTER-PROMPT 1 → LMARENA → MÉMORISATION
# ------------------------------------------------------------------------------
with tab1:
    st.header("1. Brief → Master-Prompt → LMArena → Mémorisation")

    with st.expander("ℹ️ Comment fonctionne le Pont Gratuit ?", expanded=False):
        st.markdown(
            "1. **Étape A** : Gemini (gratuit) nettoie ton brief et audite les photos client (avec prompts de sublimation).\n"
            "2. **Étape B** : l'App fabrique le **MASTER-PROMPT** complet. Tu le **copies** et le **colles** dans **lmarena.ai** (Direct Chat, modèle Max).\n"
            "3. **Étape C** : tu **colles la réponse de LMArena** ici → l'App la mémorise et remplit tout automatiquement.\n\n"
            "💡 Astuce : mets l'App à gauche et LMArena à droite (Touche Windows + flèches)."
        )

    project["raw_input"] = st.text_area(
        "Tes informations brutes (message WhatsApp du client, produit, prix, ville, objectif...)",
        value=project.get("raw_input", ""), height=150, key=f"raw_input_{rv}",
        placeholder="Exemple : Un client à Yaoundé vend un savon naturel au curcuma et miel à 5 000 FCFA pour femmes ayant taches et teint terne. Commandes sur WhatsApp (+237...).",
    )

    c_opt1, c_opt2 = st.columns([2, 1])
    with c_opt1:
        uploaded_imgs = st.file_uploader(
            "Photos brutes du client (produits, boutique, logo...)",
            type=["png", "jpg", "jpeg", "webp"], accept_multiple_files=True, key="v3_images_uploader",
        )
    with c_opt2:
        nb_spots = st.radio(
            "Nombre de spots", options=[5, 6],
            index=0 if project["brief"].get("nb_spots", 5) == 5 else 1, horizontal=True,
        )
        project["brief"]["nb_spots"] = nb_spots

    if uploaded_imgs:
        cols = st.columns(min(5, len(uploaded_imgs)))
        for idx, img_file in enumerate(uploaded_imgs):
            with cols[idx % len(cols)]:
                st.image(img_file, caption=f"CLIENT_IMG_{idx+1:02d}", use_container_width=True)

    st.subheader("🧹 Étape A — Gemini structure ton brief & audite les photos (gratuit)")
    if st.button("🧹 Analyser avec Gemini", type="primary", use_container_width=True, key="btn_clean_brief"):
        if not active_profile:
            st.error("Ajoute ta clé Gemini dans la barre latérale.")
        elif not project["raw_input"].strip() and not uploaded_imgs:
            st.warning("Écris quelques lignes d'infos ou importe des photos.")
        else:
            img_payload, names_list = [], []
            if uploaded_imgs:
                for idx, f in enumerate(uploaded_imgs):
                    tag = f"CLIENT_IMG_{idx+1:02d}_{f.name}"
                    names_list.append(tag)
                    img_payload.append((tag, f.getvalue(), guess_mime_type(f.name, "image/jpeg")))
            clean_prompt = f"""Analyse ces informations brutes (+ photos jointes s'il y en a) et structure-les en Directeur Créatif Meta Ads.
DONNÉES BRUTES :
{project['raw_input'] or '[Voir uniquement les photos jointes]'}
RETOURNE UNIQUEMENT un JSON valide :
{{
  "brief": {{"marque": "...", "secteur": "...", "produit": "...", "cible": "...", "localisation": "...", "probleme": "...", "offre_prix": "...", "cta": "...", "coordonnees": "...", "couleurs_matieres": "..."}},
  "diagnostic_strategique": "3 à 5 points : levier psychologique n°1, améliorations de l'offre, pièges à éviter.",
  "audit_images": "Si photos jointes : tableau Markdown (ID | Ce qu'on voit | UTILISABLE TEL QUEL / À SUBLIMER / À ÉCARTER | Usage recommandé) SUIVI des prompts de sublimation en anglais (9:16, Sony FX3, balance des blancs corrigée, respect strict du vrai produit/étiquette, zéro code #hex) pour chaque image À SUBLIMER. Sinon : liste des photos précises à demander au client."
}}"""
            try:
                with st.spinner("Gemini analyse ton brief et tes photos..."):
                    raw_res, elapsed = call_gemini(
                        active_profile["api_key"], selected_model,
                        project["system_memory"], clean_prompt,
                        images=img_payload or None, temperature=0.5, expect_json=True,
                    )
                parsed = extract_json_object(raw_res)
                if parsed:
                    try_fill_project_from_json(project, parsed)
                    if names_list:
                        project["images_list"] = names_list
                    log_benchmark(project, "Étape A — Brief + Audit photos", active_profile["name"], selected_model, elapsed)
                    st.session_state.mp_store.pop("mp1", None)
                    st.session_state.refresh_v += 1
                    st.success(f"Brief structuré + audit photos en {elapsed} s !")
                    st.rerun()
                else:
                    st.warning("Réponse non structurée. Voici la réponse brute :")
                    st.markdown(raw_res)
            except Exception as e:
                st.error(format_gemini_error(e))

    st.subheader("📋 Étape B — Copie le MASTER-PROMPT vers LMArena")
    if st.button("⚙️ Générer / Actualiser le Master-Prompt 1", use_container_width=True, key="btn_mp1"):
        st.session_state.mp_store["mp1"] = build_master_prompt_1(project)
    if st.session_state.mp_store.get("mp1"):
        st.code(st.session_state.mp_store["mp1"], language="markdown")
        st.caption("👆 Clique l'icône **copier** en haut à droite, colle dans **lmarena.ai** (Direct Chat → modèle Max), puis colle la réponse ci-dessous.")

    st.subheader("💾 Étape C — Colle ici la réponse de LMArena")
    lm_resp_1 = st.text_area("Réponse complète de LMArena", height=180, key=f"lm_resp_1_{rv}",
                             placeholder="Colle ici le JSON (ou le texte) renvoyé par LMArena...")
    if st.button("💾 Mémoriser la stratégie & les spots", type="primary", use_container_width=True, key="btn_ingest_1"):
        if not lm_resp_1.strip():
            st.warning("Colle d'abord la réponse de LMArena.")
        else:
            parsed = extract_json_object(lm_resp_1)
            if not parsed and active_profile:
                try:
                    with st.spinner("Gemini structure la réponse de LMArena..."):
                        parsed, elapsed = structure_with_gemini(
                            lm_resp_1,
                            '{"diagnostic_strategique": "...", "brief": {...}, "spots": [{"id": "spot_1", "angle": "...", "funnel": "...", "persona_specifique": "...", "decor_specifique": "...", "style": "...", "voix": "...", "motion": true, "end_card": "...", "afficher_prix": false, "pourquoi_ca_vend": "...", "script_brut": "..."}]}',
                            active_profile["api_key"], selected_model,
                        )
                        log_benchmark(project, "Structuration réponse LMArena", active_profile["name"], selected_model, elapsed)
                except Exception as e:
                    st.error(format_gemini_error(e))
            if parsed:
                count = try_fill_project_from_json(project, parsed)
                st.session_state.refresh_v += 1
                st.success(f"✅ {count} spot(s) mémorisé(s) !")
                st.rerun()
            else:
                st.error("Réponse non reconnue en JSON. Vérifie ta clé Gemini pour la conversion automatique ou copie les scripts ci-dessous.")

    if project.get("ai_diagnosis"):
        st.subheader("💡 Diagnostic & Améliorations proposées")
        st.info(project["ai_diagnosis"])

    if project.get("images_audit"):
        with st.expander("🖼️ Audit du Lot d'Images Client & Prompts de Sublimation", expanded=True):
            project["images_audit"] = st.text_area("Audit visuel (éditable)", value=project["images_audit"], height=240, key=f"audit_edit_{rv}")

    nb = project["brief"].get("nb_spots", 5)
    if any(project["spots"][f"spot_{i}"].get("script_brut") for i in range(1, nb + 1)):
        st.subheader(f"🎯 Les {nb} Angles mémorisés (Andromeda 2.0)")
        for i in range(1, nb + 1):
            s = project["spots"][f"spot_{i}"]
            with st.expander(f"**{s['code']} — {s['angle']}** ({s['funnel']}) • {s['style']}", expanded=False):
                st.markdown(
                    f"**Persona :** {s.get('persona_specifique') or '—'}  \n"
                    f"**Décor :** {s.get('decor_specifique') or '—'}  \n"
                    f"**Voix :** {s.get('voix')} | **End-Card :** {s.get('end_card')}  \n"
                    f"**Pourquoi ça vend :** _{s.get('pourquoi_ca_vend') or '—'}_"
                )
                s["script_brut"] = st.text_area("Script (modifiable)", value=s.get("script_brut", ""), height=120, key=f"t1_sc_{i}_{rv}")

    with st.expander("🛠️ Ajuster le Brief structuré", expanded=False):
        b = project["brief"]
        col1, col2 = st.columns(2)
        with col1:
            b["marque"] = st.text_input("Marque", value=b["marque"], key=f"br_m_{rv}")
            b["secteur"] = st.text_input("Secteur", value=b["secteur"], key=f"br_s_{rv}")
            b["produit"] = st.text_area("Produit / Service", value=b["produit"], height=75, key=f"br_p_{rv}")
            b["cible"] = st.text_input("Cible", value=b["cible"], key=f"br_c_{rv}")
            b["localisation"] = st.text_input("Localisation", value=b["localisation"], key=f"br_l_{rv}")
        with col2:
            b["probleme"] = st.text_area("Problème résolu", value=b["probleme"], height=75, key=f"br_pr_{rv}")
            b["offre_prix"] = st.text_input("Offre / Prix", value=b["offre_prix"], key=f"br_o_{rv}")
            b["cta"] = st.text_input("CTA", value=b["cta"], key=f"br_ct_{rv}")
            b["coordonnees"] = st.text_input("Coordonnées End-Card", value=b["coordonnees"], key=f"br_co_{rv}")
            b["couleurs_matieres"] = st.text_input("Couleurs & matières (sans #hex)", value=b["couleurs_matieres"], key=f"br_cm_{rv}")


# ------------------------------------------------------------------------------
# ONGLET 2 : STUDIO AUDIO (DICTION + SUNO + FLOW MUSIC via LMARENA)
# ------------------------------------------------------------------------------
with tab2:
    st.header("2. Production Audio d'un Spot (via LMArena)")
    nb = project["brief"].get("nb_spots", 5)
    spot_ids = [f"spot_{i}" for i in range(1, nb + 1)]
    chosen_id = st.selectbox(
        "Choisis le Spot à produire", options=spot_ids,
        format_func=lambda k: f"{project['spots'][k]['code']} — {project['spots'][k]['angle']} ({project['spots'][k]['funnel']})",
        key="v3_tab2_spot",
    )
    sp = project["spots"][chosen_id]
    st.caption(f"Style : **{sp['style']}** • Voix : **{sp['voix']}** • Persona : **{sp.get('persona_specifique') or 'À définir'}**")

    sp["script_brut"] = st.text_area(
        f"Script de {sp['code']} (pré-rempli depuis l'Onglet 1)",
        value=sp.get("script_brut", ""), height=130, key=f"v3_sb_{chosen_id}_{rv}",
    )

    with st.expander("✨ Option : faire améliorer ce script par LMArena (V2)", expanded=False):
        if st.button("⚙️ Générer le Master-Prompt d'amélioration", key=f"btn_imp_{chosen_id}", use_container_width=True):
            if sp["script_brut"].strip():
                st.session_state.mp_store[f"improve_{chosen_id}"] = build_master_prompt_improve_script(project, sp)
            else:
                st.warning("Il faut d'abord un script V1.")
        if st.session_state.mp_store.get(f"improve_{chosen_id}"):
            st.code(st.session_state.mp_store[f"improve_{chosen_id}"], language="markdown")
            imp_resp = st.text_area("Colle la réponse de LMArena (CRITIQUE + SCRIPT_V2)", height=150, key=f"imp_resp_{chosen_id}_{rv}")
            if st.button("💾 Remplacer par la V2", key=f"btn_imp_save_{chosen_id}", use_container_width=True):
                m = re.search(r"SCRIPT[_ ]V2\s*:\s*(.+)", imp_resp, flags=re.DOTALL | re.IGNORECASE)
                if m:
                    sp["script_brut"] = m.group(1).strip()
                    st.session_state.refresh_v += 1
                    st.success("Script V2 mémorisé !")
                    st.rerun()
                else:
                    st.error("Marqueur SCRIPT_V2: introuvable. Colle la réponse complète de LMArena.")

    st.divider()

    st.subheader("📋 Étape A — Copie le MASTER-PROMPT Audio vers LMArena")
    if st.button("⚙️ Générer le Master-Prompt 2 (Diction + Suno Pro + Flow Music)", type="primary", use_container_width=True, key=f"btn_mp2_{chosen_id}"):
        if not sp["script_brut"].strip():
            st.warning("Il faut d'abord un script.")
        else:
            st.session_state.mp_store[f"mp2_{chosen_id}"] = build_master_prompt_2(project, sp)
    if st.session_state.mp_store.get(f"mp2_{chosen_id}"):
        st.code(st.session_state.mp_store[f"mp2_{chosen_id}"], language="markdown")

    st.subheader("💾 Étape B — Colle la réponse de LMArena")
    lm_resp_2 = st.text_area("Réponse JSON de LMArena (script_poli + pack_suno + pack_flow_music)", height=160, key=f"lm_resp_2_{chosen_id}_{rv}")
    if st.button("💾 Mémoriser le pack audio", type="primary", use_container_width=True, key=f"btn_ingest_2_{chosen_id}"):
        if not lm_resp_2.strip():
            st.warning("Colle d'abord la réponse de LMArena.")
        else:
            parsed = extract_json_object(lm_resp_2)
            if not parsed and active_profile:
                try:
                    with st.spinner("Gemini structure la réponse..."):
                        parsed, elapsed = structure_with_gemini(
                            lm_resp_2,
                            '{"script_poli": "...", "pack_suno": "...", "pack_flow_music": "..."}',
                            active_profile["api_key"], selected_model,
                        )
                        log_benchmark(project, f"Structuration pack audio ({sp['code']})", active_profile["name"], selected_model, elapsed)
                except Exception as e:
                    st.error(format_gemini_error(e))
            if parsed:
                sp["script_poli"] = str(parsed.get("script_poli", ""))
                sp["pack_suno"] = str(parsed.get("pack_suno", ""))
                sp["pack_flow_music"] = str(parsed.get("pack_flow_music", ""))
                st.session_state.refresh_v += 1
                st.success("Pack audio mémorisé !")
                st.rerun()
            else:
                sp["pack_suno"] = strip_code_fences(lm_resp_2)
                st.session_state.refresh_v += 1
                st.info("Texte mémorisé tel quel dans le Pack Suno.")
                st.rerun()

    if sp.get("script_poli"):
        st.subheader("🎙️ Script Poli (à copier dans ElevenLabs / Google AI Studio TTS)")
        st.code(sp["script_poli"], language="text")
    c_aud1, c_aud2 = st.columns(2)
    with c_aud1:
        if sp.get("pack_suno"):
            st.subheader("🎵 Option A — Pack Suno Pro")
            st.text_area("Suno Pro (Lyrics + Style + Exclude)", value=sp["pack_suno"], height=240, key=f"v3_suno_{chosen_id}_{rv}")
    with c_aud2:
        if sp.get("pack_flow_music"):
            st.subheader("🎹 Option B — Google Flow Music")
            st.code(sp["pack_flow_music"], language="text")
        with st.expander("⚙️ Rappel des réglages verrouillés", expanded=True):
            st.markdown(
                "- **ElevenLabs** : Stability `45–50 %` | Speed `1.08–1.12`\n"
                "- **Google AI Studio TTS** : Voix `Charon` (micro proche, sec)\n"
                "- **Suno Pro** : Audio Influence `75–85 %` | Weirdness `15–20 %`"
            )


# ------------------------------------------------------------------------------
# ONGLET 3 : AUDIO MP3 → IMAGES 9:16 → VIDÉO & AD COPY
# ------------------------------------------------------------------------------
with tab3:
    st.header("3. Audio MP3 → Images 9:16 → Vidéo & Textes Pub")
    st.caption("⚠️ **LMArena ne peut pas écouter l'audio.** Gemini écoute et découpe tes timecodes (Étape A), puis LMArena crée les prompts Images & Vidéo parfaitement synchronisés (Étapes B & C).")

    nb = project["brief"].get("nb_spots", 5)
    spot_ids_3 = [f"spot_{i}" for i in range(1, nb + 1)]
    sid3 = st.selectbox(
        "Spot concerné", options=spot_ids_3,
        format_func=lambda k: f"{project['spots'][k]['code']} — {project['spots'][k]['angle']}",
        key="v3_tab3_spot",
    )
    sp3 = project["spots"][sid3]

    audio_file = st.file_uploader(
        f"Glisse le MP3 / WAV final de {sp3['code']} (ElevenLabs, AI Studio TTS ou Suno)",
        type=["mp3", "wav", "m4a", "ogg"], key=f"v3_aud_{sid3}",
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

    st.subheader("🎧 Étape A — Gemini écoute & découpe l'audio (timecodes réels)")
    if st.button("🎧 Lancer l'écoute Gemini", type="primary", use_container_width=True, key=f"btn_listen_{sid3}"):
        if not active_profile:
            st.error("Ajoute ta clé Gemini dans la barre latérale.")
        elif audio_bytes is None:
            st.warning("Importe d'abord le fichier audio.")
        else:
            try:
                with st.spinner("Gemini écoute l'audio et mesure les timecodes..."):
                    res, elapsed = call_gemini(
                        active_profile["api_key"], selected_model,
                        project["system_memory"],
                        build_audio_listen_prompt(project, sp3),
                        audio=(audio_file.name, audio_bytes, guess_mime_type(audio_file.name, "audio/mpeg")),
                        temperature=0.2,
                    )
                sp3["audio_analysis"] = res
                log_benchmark(project, f"Écoute audio ({sp3['code']})", active_profile["name"], selected_model, elapsed)
                st.session_state.mp_store.pop(f"mp3_{sid3}", None)
                st.success(f"Découpage audio prêt en {elapsed} s !")
                st.rerun()
            except Exception as e:
                st.error(format_gemini_error(e))

    if sp3.get("audio_analysis"):
        with st.expander("📊 Découpage audio mémorisé (timecodes)", expanded=True):
            st.markdown(sp3["audio_analysis"])

    st.divider()

    st.subheader("📋 Étape B — MASTER-PROMPT Images 9:16 → LMArena")
    if st.button("⚙️ Générer le Master-Prompt 3 (Images Ingrédients 9:16)", use_container_width=True, key=f"btn_mp3_{sid3}"):
        if not sp3.get("audio_analysis") and not (sp3.get("script_poli") or sp3.get("script_brut")):
            st.warning("Fais d'abord l'Étape A (écoute audio) ou assure-toi qu'un script existe.")
        else:
            st.session_state.mp_store[f"mp3_{sid3}"] = build_master_prompt_3(project, sp3, sid3)
    if st.session_state.mp_store.get(f"mp3_{sid3}"):
        st.code(st.session_state.mp_store[f"mp3_{sid3}"], language="markdown")
        st.caption("👆 Copie → colle dans LMArena (modèle Max) → reviens avec la réponse.")

    lm_resp_3 = st.text_area("Colle ici les prompts images renvoyés par LMArena", height=180, key=f"lm_resp_3_{sid3}_{rv}")
    if st.button("💾 Mémoriser les Prompts Images", type="primary", use_container_width=True, key=f"btn_ingest_3_{sid3}"):
        if not lm_resp_3.strip():
            st.warning("Colle d'abord la réponse de LMArena.")
        else:
            sp3["prompts_images"] = strip_code_fences(lm_resp_3)
            st.session_state.mp_store.pop(f"mp4_{sid3}", None)
            st.session_state.refresh_v += 1
            st.success("Prompts Images mémorisés !")
            st.rerun()

    if sp3.get("prompts_images"):
        sp3["prompts_images"] = st.text_area(
            f"Prompts Images Ingrédients 9:16 ({sp3['code']}) — à générer dans LMArena",
            value=sp3["prompts_images"], height=260, key=f"v3_pimg_{sid3}_{rv}",
        )

    st.divider()

    st.subheader("🎬 Étape C — MASTER-PROMPT Vidéo + CapCut + Ad Copy → LMArena")
    c_e1, c_e2 = st.columns(2)
    target_engine = c_e1.radio(
        "Moteur vidéo cible",
        ["Google Flow (Omni 2.1 — 3 s à 10 s)", "Google Vids (3 s à 7 s par Start Frame)"],
        horizontal=True, key=f"v3_eng_{sid3}",
    )
    use_motion = c_e2.checkbox("Motion Design & pictogrammes lumineux", value=bool(sp3.get("motion", True)), key=f"v3_mot_{sid3}")

    if st.button("⚙️ Générer le Master-Prompt 4 (Vidéo + CapCut + Textes Pub)", use_container_width=True, key=f"btn_mp4_{sid3}"):
        if not sp3.get("prompts_images", "").strip():
            st.warning("Mémorise d'abord les Prompts Images (Étape B).")
        else:
            st.session_state.mp_store[f"mp4_{sid3}"] = build_master_prompt_4(project, sp3, target_engine, use_motion)
    if st.session_state.mp_store.get(f"mp4_{sid3}"):
        st.code(st.session_state.mp_store[f"mp4_{sid3}"], language="markdown")

    lm_resp_4 = st.text_area("Colle ici la réponse complète de LMArena (Prompts Vidéo + Guide CapCut + Textes Pub)", height=200, key=f"lm_resp_4_{sid3}_{rv}")
    if st.button("💾 Mémoriser Prompts Vidéo + Guide + Ad Copy", type="primary", use_container_width=True, key=f"btn_ingest_4_{sid3}"):
        if not lm_resp_4.strip():
            st.warning("Colle d'abord la réponse de LMArena.")
        else:
            sp3["prompts_video"] = strip_code_fences(lm_resp_4)
            st.session_state.refresh_v += 1
            st.success("Prompts Vidéo + Guide CapCut + Textes Pub mémorisés !")
            st.rerun()

    if sp3.get("prompts_video"):
        sp3["prompts_video"] = st.text_area(
            f"Prompts Vidéo, Guide CapCut & Textes Pub ({sp3['code']})",
            value=sp3["prompts_video"], height=360, key=f"v3_pvid_{sid3}_{rv}",
        )


# ------------------------------------------------------------------------------
# ONGLET 4 : CHECKLIST & EXPORT
# ------------------------------------------------------------------------------
with tab4:
    st.header("4. Checklist Qualité & Export Campagne")
    c_chk, c_exp = st.columns([3, 2])
    with c_chk:
        st.subheader("✅ Filtre Anti-Failles avant sponsorisation")
        done = 0
        for i, lbl in enumerate(CHECKLIST_ITEMS):
            v = st.checkbox(lbl, value=project["checklist"].get(str(i), False), key=f"v3_chk_{i}")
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
            mime="text/markdown", use_container_width=True,
        )

    st.divider()
    st.subheader("📍 Chronologie du Workflow")
    cols = st.columns(3)
    for idx, (label, done_flag) in enumerate(get_workflow_status(project)):
        with cols[idx % 3]:
            st.metric(label, "✅ Fait" if done_flag else "⬜ En attente")

    st.divider()
    st.subheader("⏱️ Journal des appels Gemini (comparaison de tes comptes)")
    if project.get("benchmark_logs"):
        st.dataframe(project["benchmark_logs"], use_container_width=True)
    else:
        st.caption("Les appels Gemini (brief, audit photos, écoute audio, structuration) apparaîtront ici avec le compte et le modèle utilisé.")

    st.divider()
    st.subheader("🧠 Mémoire Système (injectée dans CHAQUE Master-Prompt LMArena)")
    project["system_memory"] = st.text_area(
        "Règles ORBINOV + Andromeda 2.0",
        value=project.get("system_memory", DEFAULT_SYSTEM_MEMORY), height=240, key=f"sysmem_{rv}",
    )
    if st.button("↩️ Réinitialiser la mémoire par défaut"):
        project["system_memory"] = DEFAULT_SYSTEM_MEMORY
        st.session_state.refresh_v += 1
        st.rerun()
