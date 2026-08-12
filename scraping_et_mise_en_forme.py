import requests
import csv
import time
import pandas as pd
import re
import urllib.parse
from bs4 import BeautifulSoup
from openai import OpenAI
from urllib.parse import urlparse
import hashlib
import json
import os
import math

# ========================
# CONFIGURATION API
# ========================
API_KEY = 'AIzaSyD_r5aMMJs15TMEVZn_rNOHxUXmQ7MS9_M'

# Configuration pour l'enrichissement
from config import (
    OPENAI_API_KEY,
    GOOGLE_SEARCH_API_KEY,
    GOOGLE_SEARCH_ENGINE_ID,
    LINKEDIN,
    PAPPERS,
    HEADERS
)

client = OpenAI(api_key=OPENAI_API_KEY)
COHERENCE_CACHE_FILE = "cache_coherence_chatgpt.json"

# Configuration pour le calcul de distance
SLEEP_BETWEEN_CALLS = 0.5  # 500ms entre requêtes
MODE = "driving"  # driving, walking, bicycling, transit
LANGUAGE = "fr"
UNITS = "metric"

# ========================
# BASE DES DÉPARTEMENTS
# ========================
departements = {
    "01": ("Ain (01)", "Auvergne-Rhône-Alpes"),
    "02": ("Aisne (02)", "Hauts-de-France"),
    "03": ("Allier (03)", "Auvergne-Rhône-Alpes"),
    "04": ("Alpes-de-Haute-Provence (04)", "Provence-Alpes-Côte d'Azur"),
    "05": ("Hautes-Alpes (05)", "Provence-Alpes-Côte d'Azur"),
    "06": ("Alpes-Maritimes (06)", "Provence-Alpes-Côte d'Azur"),
    "07": ("Ardèche (07)", "Auvergne-Rhône-Alpes"),
    "08": ("Ardennes (08)", "Grand Est"),
    "09": ("Ariège (09)", "Occitanie"),
    "10": ("Aube (10)", "Grand Est"),
    "11": ("Aude (11)", "Occitanie"),
    "12": ("Aveyron (12)", "Occitanie"),
    "13": ("Bouches-du-Rhône (13)", "Provence-Alpes-Côte d'Azur"),
    "14": ("Calvados (14)", "Normandie"),
    "15": ("Cantal (15)", "Auvergne-Rhône-Alpes"),
    "16": ("Charente (16)", "Nouvelle-Aquitaine"),
    "17": ("Charente-Maritime (17)", "Nouvelle-Aquitaine"),
    "18": ("Cher (18)", "Centre-Val de Loire"),
    "19": ("Corrèze (19)", "Nouvelle-Aquitaine"),
    "21": ("Côte-d'Or (21)", "Bourgogne-Franche-Comté"),
    "22": ("Côtes-d'Armor (22)", "Bretagne"),
    "23": ("Creuse (23)", "Nouvelle-Aquitaine"),
    "24": ("Dordogne (24)", "Nouvelle-Aquitaine"),
    "25": ("Doubs (25)", "Bourgogne-Franche-Comté"),
    "26": ("Drôme (26)", "Auvergne-Rhône-Alpes"),
    "27": ("Eure (27)", "Normandie"),
    "28": ("Eure-et-Loir (28)", "Centre-Val de Loire"),
    "29": ("Finistère (29)", "Bretagne"),
    "2A": ("Corse-du-Sud (2A)", "Corse"),
    "2B": ("Haute-Corse (2B)", "Corse"),
    "30": ("Gard (30)", "Occitanie"),
    "31": ("Haute-Garonne (31)", "Occitanie"),
    "32": ("Gers (32)", "Occitanie"),
    "33": ("Gironde (33)", "Nouvelle-Aquitaine"),
    "34": ("Hérault (34)", "Occitanie"),
    "35": ("Ille-et-Vilaine (35)", "Bretagne"),
    "36": ("Indre (36)", "Centre-Val de Loire"),
    "37": ("Indre-et-Loire (37)", "Centre-Val de Loire"),
    "38": ("Isère (38)", "Auvergne-Rhône-Alpes"),
    "39": ("Jura (39)", "Bourgogne-Franche-Comté"),
    "40": ("Landes (40)", "Nouvelle-Aquitaine"),
    "41": ("Loir-et-Cher (41)", "Centre-Val de Loire"),
    "42": ("Loire (42)", "Auvergne-Rhône-Alpes"),
    "43": ("Haute-Loire (43)", "Auvergne-Rhône-Alpes"),
    "44": ("Loire-Atlantique (44)", "Pays de la Loire"),
    "45": ("Loiret (45)", "Centre-Val de Loire"),
    "46": ("Lot (46)", "Occitanie"),
    "47": ("Lot-et-Garonne (47)", "Nouvelle-Aquitaine"),
    "48": ("Lozère (48)", "Occitanie"),
    "49": ("Maine-et-Loire (49)", "Pays de la Loire"),
    "50": ("Manche (50)", "Normandie"),
    "51": ("Marne (51)", "Grand Est"),
    "52": ("Haute-Marne (52)", "Grand Est"),
    "53": ("Mayenne (53)", "Pays de la Loire"),
    "54": ("Meurthe-et-Moselle (54)", "Grand Est"),
    "55": ("Meuse (55)", "Grand Est"),
    "56": ("Morbihan (56)", "Bretagne"),
    "57": ("Moselle (57)", "Grand Est"),
    "58": ("Nièvre (58)", "Bourgogne-Franche-Comté"),
    "59": ("Nord (59)", "Hauts-de-France"),
    "60": ("Oise (60)", "Hauts-de-France"),
    "61": ("Orne (61)", "Normandie"),
    "62": ("Pas-de-Calais (62)", "Hauts-de-France"),
    "63": ("Puy-de-Dôme (63)", "Auvergne-Rhône-Alpes"),
    "64": ("Pyrénées-Atlantiques (64)", "Nouvelle-Aquitaine"),
    "65": ("Hautes-Pyrénées (65)", "Occitanie"),
    "66": ("Pyrénées-Orientales (66)", "Occitanie"),
    "67": ("Bas-Rhin (67)", "Grand Est"),
    "68": ("Haut-Rhin (68)", "Grand Est"),
    "69": ("Rhône (69)", "Auvergne-Rhône-Alpes"),
    "70": ("Haute-Saône (70)", "Bourgogne-Franche-Comté"),
    "71": ("Saône-et-Loire (71)", "Bourgogne-Franche-Comté"),
    "72": ("Sarthe (72)", "Pays de la Loire"),
    "73": ("Savoie (73)", "Auvergne-Rhône-Alpes"),
    "74": ("Haute-Savoie (74)", "Auvergne-Rhône-Alpes"),
    "75": ("Paris (75)", "Île-de-France"),
    "76": ("Seine-Maritime (76)", "Normandie"),
    "77": ("Seine-et-Marne (77)", "Île-de-France"),
    "78": ("Yvelines (78)", "Île-de-France"),
    "79": ("Deux-Sèvres (79)", "Nouvelle-Aquitaine"),
    "80": ("Somme (80)", "Hauts-de-France"),
    "81": ("Tarn (81)", "Occitanie"),
    "82": ("Tarn-et-Garonne (82)", "Occitanie"),
    "83": ("Var (83)", "Provence-Alpes-Côte d'Azur"),
    "84": ("Vaucluse (84)", "Provence-Alpes-Côte d'Azur"),
    "85": ("Vendée (85)", "Pays de la Loire"),
    "86": ("Vienne (86)", "Nouvelle-Aquitaine"),
    "87": ("Haute-Vienne (87)", "Nouvelle-Aquitaine"),
    "88": ("Vosges (88)", "Grand Est"),
    "89": ("Yonne (89)", "Bourgogne-Franche-Comté"),
    "90": ("Territoire de Belfort (90)", "Bourgogne-Franche-Comté"),
    "91": ("Essonne (91)", "Île-de-France"),
    "92": ("Hauts-de-Seine (92)", "Île-de-France"),
    "93": ("Seine-Saint-Denis (93)", "Île-de-France"),
    "94": ("Val-de-Marne (94)", "Île-de-France"),
    "95": ("Val-d'Oise (95)", "Île-de-France"),
    "971": ("Guadeloupe (971)", "Guadeloupe"),
    "972": ("Martinique (972)", "Martinique"),
    "973": ("Guyane (973)", "Guyane"),
    "974": ("La Réunion (974)", "La Réunion"),
    "976": ("Mayotte (976)", "Mayotte")
}

# ========================
# FONCTIONS DE SCRAPING
# ========================

def rechercher_lieux(query, max_results=50):
    """Effectue une recherche de lieux via Google Maps API"""
    url = 'https://maps.googleapis.com/maps/api/place/textsearch/json'
    lieux = []
    next_page_token = None
    
    while True:
        params = {
            'query': query,
            'key': API_KEY,
            'language': 'fr'
        }
        
        if next_page_token:
            params['pagetoken'] = next_page_token
            time.sleep(2)
        
        response = requests.get(url, params=params)
        data = response.json()
        
        if data.get('status') != 'OK':
            print(f"❌ Erreur API: {data.get('status')}")
            break
        
        lieux.extend(data.get('results', []))
        next_page_token = data.get('next_page_token')
        
        if not next_page_token or len(lieux) >= max_results:
            break
        
        time.sleep(2)
    
    return lieux[:max_results]

def rechercher_entreprises(secteur, departement, ville='', code_postal='', max_results=5000, output_file='resultats.csv'):
    """Recherche les entreprises et sauvegarde dans un CSV"""
    query_parts = [secteur]
    
    if code_postal:
        query_parts.append(code_postal)
    if ville:
        query_parts.append(ville)
    
    query_parts.append(departement)
    query_parts.append('France')
    
    query = ' '.join(query_parts)
    print(f"🔍 Requête Google Maps : {query}")
    
    resultats = []
    lieux = rechercher_lieux(query, max_results=max_results)
    
    for lieu in lieux:
        title = lieu.get('name', '')
        address = lieu.get('formatted_address', '')
        category = ', '.join(lieu.get('types', [])) if lieu.get('types') else ''
        place_id = lieu.get('place_id', '')
        
        # Récupérer les détails incluant le téléphone ET le site web
        if place_id:
            details = get_place_details(place_id)
            phone = details.get('phoneNumber', '')
            website = details.get('website', '')
        else:
            phone = ''
            website = ''
        
        print(f"✅ {title} | {phone} | {website}")
        
        resultats.append({
            'title': title,
            'address': address,
            'category': category,
            'phoneNumber': phone,
            'website': website
        })
    
    # Sauvegarde CSV en UTF-8 avec accents - IMPORTANT: inclure 'website' dans les fieldnames
    with open(output_file, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['title', 'address', 'category', 'phoneNumber', 'website'])
        writer.writeheader()
        writer.writerows(resultats)
    
    print(f"\n✅ Résultats enregistrés dans : {output_file}")
    return output_file

def get_phone_number(place_id):
    """Obtient le numéro de téléphone via le place_id"""
    url = 'https://maps.googleapis.com/maps/api/place/details/json'
    params = {
        'place_id': place_id,
        'fields': 'formatted_phone_number',
        'key': API_KEY,
        'language': 'fr'
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    if data.get('status') == 'OK':
        return data['result'].get('formatted_phone_number', '')
    return ''

def get_place_details(place_id):
    """Obtient les détails complets du lieu (téléphone + website)"""
    url = 'https://maps.googleapis.com/maps/api/place/details/json'
    params = {
        'place_id': place_id,
        'fields': 'formatted_phone_number,website',
        'key': API_KEY,
        'language': 'fr'
    }
    
    response = requests.get(url, params=params)
    data = response.json()
    
    if data.get('status') == 'OK':
        result = data['result']
        return {
            'phoneNumber': result.get('formatted_phone_number', ''),
            'website': result.get('website', '')
        }
    return {'phoneNumber': '', 'website': ''}

# ========================
# FONCTIONS DE MISE EN FORME
# ========================

def format_phone_number(number):
    """Formate les numéros de téléphone au format français"""
    number = re.sub(r'\D', '', str(number))
    
    if number.startswith('0033'):
        number = number[4:]
    elif number.startswith('33'):
        number = number[2:]
    elif number.startswith('0'):
        number = number[1:]
    
    if len(number) == 9:
        number = '+33' + number
        return re.sub(r'(\+33)(\d)(\d{2})(\d{2})(\d{2})(\d{2})', r'\1 \2 \3 \4 \5 \6', number)
    else:
        return number

def extraire_adresse(adresse):
    """Extrait rue, code postal et ville depuis une adresse complète"""
    adresse = re.sub(r'\xa0', ' ', str(adresse)).strip()
    adresse = re.sub(r'\s+', ' ', adresse)
    
    match = re.search(r'^(.*?)(\d{5})\s+(.+)$', adresse)
    
    if match:
        return match.group(1).strip(), match.group(2).strip(), match.group(3).strip()
    return adresse, '', ''

def traiter_fichier_csv(file_path, secteur_activite="Rénovation"):
    """Applique la mise en forme au fichier CSV"""
    try:
        print(f"\n🔄 Début de la mise en forme du fichier : {file_path}")
        
        # Lecture du fichier CSV (détecte automatiquement ; ou , comme séparateur)
        with open(file_path, 'r', encoding='utf-8') as f:
            first_line = f.readline()
            delimiter = ';' if ';' in first_line else ','
        
        df = pd.read_csv(file_path, delimiter=delimiter)
        
        # ✅ 1) Renommer les colonnes
        df.rename(columns={
            "title": "Compte: nom du compte",
            "address": "adresse",
            "phoneNumber": "Téléphone",
            "website": "Compte : Site web",
            "category": "Compte : Sous-type d'activité"
        }, inplace=True)
        
        # ✅ Remplacer les valeurs vides de Site web par "❌"
        if "Compte : Site web" in df.columns:
            df["Compte : Site web"] = df["Compte : Site web"].fillna("❌")
            df["Compte : Site web"] = df["Compte : Site web"].replace("", "❌")
        
        # ✅ 2) Supprimer certaines colonnes si elles existent
        colonnes_a_supprimer = [
            "placeUrl", "rating", "reviewCount", "plusCode", "currentStatus",
            "imgUrl", "isClaimed", "lundi", "mardi", "mercredi", "jeudi",
            "vendredi", "samedi", "dimanche", "query", "timestamp", "info"
        ]
        df.drop(columns=[col for col in colonnes_a_supprimer if col in df.columns], inplace=True)
        
        # ✅ 3) Nettoyer les ; et , dans toutes les cellules
        df = df.applymap(lambda x: re.sub(r'[;,]', '', str(x)) if pd.notnull(x) else x)
        
        # 🔹 Traitement de l'adresse
        if 'adresse' in df.columns:
            df[['Compte : rue de facturation', 'Compte : code postal de facturation', 'Compte : ville de facturation']] = df['adresse'].apply(lambda x: pd.Series(extraire_adresse(x)))
        
        # 🔹 Formatage des téléphones
        if 'Téléphone' in df.columns:
            processed_rows = []
            for phones in df['Téléphone']:
                phone_list = str(phones).split(',')
                formatted = [format_phone_number(p) for p in phone_list if p.strip()]
                processed_rows.append(formatted)
            
            max_cols = max(len(r) for r in processed_rows) if processed_rows else 0
            for i in range(max_cols):
                df[f'Téléphone_{i+1}'] = [r[i] if i < len(r) else None for r in processed_rows]
            
            df.drop(columns=['Téléphone'], inplace=True)
        
        # 🔹 Ajout des colonnes Département et Région
        if 'Compte : code postal de facturation' in df.columns:
            def get_dept_region(cp):
                cp = str(cp).strip()
                if len(cp) >= 2:
                    dept_code = cp[:2]
                    if dept_code in departements:
                        return departements[dept_code]
                return ('Inconnu', 'Inconnue')
            
            df[['Compte : Départements', 'Compte : Régions']] = df['Compte : code postal de facturation'].apply(lambda x: pd.Series(get_dept_region(x)))
        
        # ✅ 4) Supprimer tous les "France" dans Compte : ville de facturation
        if 'Compte : ville de facturation' in df.columns:
            df['Compte : ville de facturation'] = df['Compte : ville de facturation'].str.replace(r'\bFrance\b', '', regex=True).str.strip()
        
        # ✅ 5) Modifier les noms si tous les "Compte : nom du compte" sont identiques
        if 'Compte: nom du compte' in df.columns and 'Compte : ville de facturation' in df.columns:
            if df['Compte: nom du compte'].nunique() == 1:
                df['Compte: nom du compte'] = df['Compte: nom du compte'] + ' ' + df['Compte : ville de facturation']
        
        # ✅ 6) Supprimer la colonne adresse après traitement
        if 'adresse' in df.columns:
            df.drop(columns=['adresse'], inplace=True)
        
        # ✨ Colonnes fixes (avec secteur d'activité personnalisable)
        df["Compte : devise du compte"] = "EUR"
        df["Compte: Pays de facturation"] = "France"
        df["Secteur d'activité"] = secteur_activite  # ⬅️ Utilise le paramètre
        df["Compte principal"] = ""
        
        print(f"✅ Mise en forme terminée")
        return df
        
    except Exception as e:
        print(f"❌ Erreur lors du traitement : {e}")
        return None

# ========================
# FONCTIONS D'ENRICHISSEMENT
# ========================

def load_coherence_cache():
    """Charge le cache de cohérence ChatGPT"""
    if os.path.exists(COHERENCE_CACHE_FILE):
        with open(COHERENCE_CACHE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_coherence_cache(cache):
    """Sauvegarde le cache de cohérence ChatGPT"""
    with open(COHERENCE_CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)

def normalize_text(value):
    """Normalise le texte pour comparaison"""
    if not value:
        return ""
    value = str(value).lower()
    value = re.sub(r"https?://", "", value)
    value = re.sub(r"www\.", "", value)
    value = re.sub(r"[^a-z0-9]", " ", value)
    value = re.sub(r"\s+", " ", value)
    return value.strip()

def extract_domain(url):
    """Extrait le domaine d'une URL"""
    try:
        return urlparse(str(url)).netloc.lower().replace("www.", "")
    except:
        return ""

def nettoyer_url(url):
    """Nettoie et valide une URL"""
    if not url:
        return None
    try:
        parsed = urlparse(url)
        return parsed.geturl()
    except:
        return url.strip()

def build_coherence_prompt(nom, site, linkedin):
    """Construit le prompt pour ChatGPT"""
    return f"""
Tu es un système de vérification de cohérence d'entreprises.

Réponds STRICTEMENT par un seul caractère :
✅ ⚠️ ❌

Nom du compte :
"{nom}"

Site web :
"{site}"

LinkedIn :
"{linkedin}"

Règles :
- ✅ : même entreprise avec forte certitude
- ⚠️ : possible mais doute (filiale, marque, holding)
- ❌ : incohérent ou faux

Réponds uniquement par le caractère.
""".strip()

def verifier_coherence_chatgpt(nom, site, linkedin, cache):
    """Vérifie la cohérence avec ChatGPT"""
    key_raw = f"{normalize_text(nom)}|{extract_domain(site)}|{extract_domain(linkedin) if linkedin else 'NO_LI'}"
    cache_key = hashlib.md5(key_raw.encode()).hexdigest()

    if cache_key in cache:
        return cache[cache_key]

    prompt = build_coherence_prompt(nom, site, linkedin)

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=20,
            temperature=0
        )

        result = response.choices[0].message.content.strip()
        if result not in ["✅", "⚠️", "❌"]:
            result = "⚠️"

    except Exception as e:
        print(f"[ChatGPT] Erreur cohérence {nom} : {e}")
        result = "⚠️"

    cache[cache_key] = result
    return result

def extract_linkedin_profile_link(website_url):
    """Scan du site pour trouver un lien LinkedIn"""
    if not website_url or website_url == "❌":
        return None

    try:
        response = requests.get(
            website_url,
            headers=HEADERS,
            timeout=12,
            allow_redirects=True
        )
        response.raise_for_status()

        if 'text/html' not in response.headers.get('Content-Type', ''):
            return None

        soup = BeautifulSoup(response.text, 'html.parser')
        links = soup.find_all('a', href=True)

        for tag in links:
            href = urllib.parse.unquote(tag['href'])

            if (
                "linkedin.com/company" in href
                and not re.search(r'linkedin\.com/(share|sharer|sharing)', href)
            ):
                return nettoyer_url(href.strip())

    except Exception as e:
        print(f"[LinkedIn Scan] Erreur pour {website_url} : {e}")

    return None

def recherche_linkedin_programmable(nom_entreprise, ville):
    """Recherche LinkedIn via Google Custom Search"""
    query = f"linkedin {nom_entreprise} {ville}".strip()
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": GOOGLE_SEARCH_API_KEY,
        "cx": LINKEDIN,
        "q": query,
        "num": 1
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        if "items" in data:
            link = data["items"][0].get("link", "")
            if "linkedin.com/company" in link:
                return nettoyer_url(link)

    except Exception as e:
        print(f"[Recherche LinkedIn] Erreur pour {nom_entreprise} : {e}")

    return None

def recherche_pappers_programmable(nom_entreprise, ville):
    """Recherche Pappers via Google Custom Search"""
    query = f"pappers {nom_entreprise} {ville}".strip()
    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": GOOGLE_SEARCH_API_KEY,
        "cx": PAPPERS,
        "q": query,
        "num": 1
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        data = response.json()

        if "items" in data:
            link = data["items"][0].get("link", "")
            if "pappers.fr" in link:
                return nettoyer_url(link)

    except Exception as e:
        print(f"[Recherche Pappers] Erreur pour {nom_entreprise} : {e}")

    return None

def enrichir_donnees(df):
    """Enrichit les données avec LinkedIn, Pappers et cohérence"""
    print("\n" + "=" * 60)
    print("ENRICHISSEMENT DES DONNÉES")
    print("=" * 60)
    
    # ----------------------------
    # LINKEDIN
    # ----------------------------
    print("\n🔗 Recherche des comptes LinkedIn...")
    linkedin_links = []
    total = len(df)

    for idx, row in df.iterrows():
        nom = row.get("Compte: nom du compte", "")
        ville = row.get("Compte : ville de facturation", "")
        site = row.get("Compte : Site web", "")

        # Essayer d'abord de scanner le site web
        linkedin = extract_linkedin_profile_link(site) if site and site != "❌" else None

        # Si pas trouvé, rechercher via Google
        if not linkedin:
            linkedin = recherche_linkedin_programmable(nom, ville)

        linkedin_links.append(linkedin if linkedin else "❌")

        if (idx + 1) % 20 == 0 or (idx + 1) == total:
            print(f"🔗 LinkedIn : {idx + 1}/{total} comptes traités")

        time.sleep(1.2)

    df["Compte : LinkedIn entreprise"] = linkedin_links

    # ----------------------------
    # PAPPERS
    # ----------------------------
    print("\n🔎 Recherche Pappers...")
    pappers_links = []

    for idx, row in df.iterrows():
        nom = row.get("Compte: nom du compte", "")
        ville = row.get("Compte : ville de facturation", "")

        pappers = recherche_pappers_programmable(nom, ville)
        pappers_links.append(pappers if pappers else "❌")

        if (idx + 1) % 20 == 0 or (idx + 1) == total:
            print(f"🔎 Pappers : {idx + 1}/{total} comptes traités")

        time.sleep(1.2)

    df["Compte : lien Pappers"] = pappers_links

    # ----------------------------
    # COHÉRENCE (IA)
    # ----------------------------
    print("\n🧠 Vérification de cohérence Site ↔ Nom / LinkedIn ↔ Site...")
    cache = load_coherence_cache()

    coherence_site = []
    coherence_linkedin = []

    for idx, row in df.iterrows():
        nom = row.get("Compte: nom du compte", "")
        site = row.get("Compte : Site web", "❌")
        linkedin = row.get("Compte : LinkedIn entreprise", "❌")

        # --- SITE ---
        if not site or str(site).strip() == "" or site == "❌":
            coherence_site.append("❌")
        else:
            result_site = verifier_coherence_chatgpt(nom, site, "", cache)
            coherence_site.append(f"{site} {result_site}")

        # --- LINKEDIN ---
        if not linkedin or str(linkedin).strip() == "" or linkedin == "❌":
            coherence_linkedin.append("❌")
        else:
            result_li = verifier_coherence_chatgpt(nom, site, linkedin, cache)
            coherence_linkedin.append(f"{linkedin} {result_li}")

        if (idx + 1) % 20 == 0 or (idx + 1) == total:
            print(f"🧠 Cohérence : {idx + 1}/{total} comptes traités")

        time.sleep(0.4)

    df["Compte : Site web"] = coherence_site
    df["Compte : LinkedIn entreprise"] = coherence_linkedin

    save_coherence_cache(cache)
    
    return df

# ========================
# CALCUL DE DISTANCE
# ========================

def get_distance_matrix(origin: str, destination: str) -> dict:
    """
    Retourne un dict avec durée (text+seconds) et distance (text+meters), ou erreur.
    """
    url = "https://maps.googleapis.com/maps/api/distancematrix/json"
    params = {
        "origins": origin,
        "destinations": destination,
        "key": API_KEY,
        "mode": MODE,
        "language": LANGUAGE,
        "units": UNITS,
    }

    r = requests.get(url, params=params, timeout=30)
    r.raise_for_status()
    data = r.json()

    if data.get("status") != "OK":
        return {"ok": False, "error": f"API status={data.get('status')}", "raw": data}

    rows = data.get("rows", [])
    if not rows or not rows[0].get("elements"):
        return {"ok": False, "error": "No rows/elements returned", "raw": data}

    el = rows[0]["elements"][0]
    if el.get("status") != "OK":
        return {"ok": False, "error": f"Element status={el.get('status')}", "raw": data}

    duration = el.get("duration", {})
    distance = el.get("distance", {})

    return {
        "ok": True,
        "duration_text": duration.get("text", "N/A"),
        "duration_seconds": duration.get("value", None),
        "distance_text": distance.get("text", "N/A"),
        "distance_meters": distance.get("value", None),
    }

def seconds_to_minutes(seconds) -> str:
    """Convertit les secondes en minutes"""
    if seconds is None or (isinstance(seconds, float) and math.isnan(seconds)):
        return "N/A"
    try:
        minutes = int(round(float(seconds) / 60.0))
        return str(minutes)
    except Exception:
        return "N/A"

def calculer_distances(df, adresse_depart):
    """Calcule les distances depuis une adresse de départ"""
    print("\n" + "=" * 60)
    print("CALCUL DES DISTANCES")
    print("=" * 60)
    print(f"📍 Adresse de départ : {adresse_depart}\n")
    
    # Créer la colonne d'adresse complète si elle n'existe pas
    if "adresse complète" not in df.columns:
        # Construire l'adresse complète à partir des colonnes disponibles
        if all(col in df.columns for col in ["Compte : rue de facturation", "Compte : code postal de facturation", "Compte : ville de facturation"]):
            df["adresse complète"] = (
                df["Compte : rue de facturation"].fillna("") + ", " +
                df["Compte : code postal de facturation"].fillna("").astype(str) + " " +
                df["Compte : ville de facturation"].fillna("")
            )
        else:
            print("⚠️ Impossible de créer l'adresse complète. Colonnes manquantes.")
            return df
    
    # Colonnes résultat
    out_col_minutes = "Distance (min)"
    out_col_duration_text = "Durée (texte)"
    out_col_distance_text = "Distance (texte)"
    
    # Init colonnes
    df[out_col_minutes] = ""
    df[out_col_duration_text] = ""
    df[out_col_distance_text] = ""
    
    total = len(df)
    
    for i in range(total):
        dest = str(df.at[i, "adresse complète"]) if pd.notna(df.at[i, "adresse complète"]) else ""
        dest = dest.strip()
        
        if not dest:
            df.at[i, out_col_minutes] = ""
            df.at[i, out_col_duration_text] = ""
            df.at[i, out_col_distance_text] = ""
            continue
        
        # Délai entre requêtes
        time.sleep(SLEEP_BETWEEN_CALLS)
        
        try:
            res = get_distance_matrix(adresse_depart, dest)
            if res["ok"]:
                df.at[i, out_col_minutes] = seconds_to_minutes(res.get("duration_seconds"))
                df.at[i, out_col_duration_text] = res.get("duration_text", "N/A")
                df.at[i, out_col_distance_text] = res.get("distance_text", "N/A")
                print(f"✅ [{i+1}/{total}] {dest[:50]}... -> {df.at[i, out_col_minutes]} min")
            else:
                df.at[i, out_col_minutes] = "Erreur"
                df.at[i, out_col_duration_text] = res.get("error", "Erreur")
                df.at[i, out_col_distance_text] = ""
                print(f"⚠️  [{i+1}/{total}] {dest[:50]}... -> {res.get('error')}")
        except requests.HTTPError as e:
            df.at[i, out_col_minutes] = "Erreur"
            df.at[i, out_col_duration_text] = f"HTTPError: {e}"
            df.at[i, out_col_distance_text] = ""
            print(f"❌ [{i+1}/{total}] HTTPError: {e}")
        except Exception as e:
            df.at[i, out_col_minutes] = "Erreur"
            df.at[i, out_col_duration_text] = f"Exception: {e}"
            df.at[i, out_col_distance_text] = ""
            print(f"❌ [{i+1}/{total}] Exception: {e}")
    
    print(f"\n✅ Calcul des distances terminé !")
    return df

# ========================
# PROGRAMME PRINCIPAL
# ========================

if __name__ == '__main__':
    print("=" * 60)
    print("SCRAPING GOOGLE MAPS + MISE EN FORME AUTOMATIQUE")
    print("=" * 60)
    
    # Collecte des informations
    secteur_activite = input("\nVeuillez entrer le secteur d'activité : ")
    champ_secteur = input("Veuillez entrer le champ 'Secteur d'activité' (par défaut: Rénovation) : ").strip()
    if not champ_secteur:
        champ_secteur = "Rénovation"
    
    departement = input("Veuillez entrer le département : ")
    ville = input("Veuillez entrer le nom de la ville (optionnel) : ")
    code_postal = input("Veuillez entrer le code postal (optionnel) : ")
    
    # Demander si enrichissement souhaité
    enrichissement = input("\nSouhaitez-vous enrichir les données (LinkedIn + Pappers + Cohérence) ? (o/n) : ").strip().lower()
    
    # Demander si calcul de distance souhaité
    calcul_distance = input("Souhaitez-vous calculer les distances depuis une adresse ? (o/n) : ").strip().lower()
    adresse_depart = None
    if calcul_distance == 'o':
        adresse_depart = input("Veuillez entrer l'adresse de départ (ex: 12 rue..., Paris) : ").strip()
    
    # Nom du fichier de sortie
    fichier_brut = 'entreprises_resultats.csv'
    
    # Étape 1 : Scraping
    print("\n" + "=" * 60)
    print("ÉTAPE 1 : SCRAPING DES DONNÉES")
    print("=" * 60)
    
    fichier_cree = rechercher_entreprises(
        secteur=secteur_activite,
        departement=departement,
        ville=ville,
        code_postal=code_postal,
        max_results=50,
        output_file=fichier_brut
    )
    
    # Étape 2 : Mise en forme
    print("\n" + "=" * 60)
    print("ÉTAPE 2 : MISE EN FORME DES DONNÉES")
    print("=" * 60)
    
    df_traite = traiter_fichier_csv(fichier_cree, secteur_activite=champ_secteur)
    
    if df_traite is None:
        print("❌ Erreur lors de la mise en forme. Arrêt du programme.")
        exit(1)
    
    # Sauvegarder le fichier traité
    fichier_final = fichier_cree.replace('.csv', '_traite.csv')
    df_traite.to_csv(fichier_final, index=False, sep=',', encoding='utf-8-sig')
    print(f"✅ Fichier traité sauvegardé : {fichier_final}")
    
    # Étape 3 : Enrichissement (optionnel)
    if enrichissement == 'o':
        try:
            print("\n" + "=" * 60)
            print("ÉTAPE 3 : ENRICHISSEMENT DES DONNÉES")
            print("=" * 60)
            
            # Enrichir
            df_enrichi = enrichir_donnees(df_traite)
            
            # Sauvegarder le fichier enrichi
            fichier_enrichi = fichier_final.replace('_traite.csv', '_enrichi.csv')
            df_enrichi.to_csv(fichier_enrichi, index=False, sep=',', encoding='utf-8-sig')
            
            print(f"\n✅ Fichier enrichi créé : {fichier_enrichi}")
            df_traite = df_enrichi
            fichier_final = fichier_enrichi
            
        except Exception as e:
            print(f"\n⚠️ Erreur lors de l'enrichissement : {e}")
            print("Le fichier de base (sans enrichissement) reste disponible.")
    
    # Étape 4 : Calcul de distance (optionnel)
    if calcul_distance == 'o' and adresse_depart:
        try:
            print("\n" + "=" * 60)
            print("ÉTAPE 4 : CALCUL DES DISTANCES")
            print("=" * 60)
            
            # Calculer les distances
            df_distances = calculer_distances(df_traite, adresse_depart)
            
            # Sauvegarder le fichier avec distances
            fichier_distances = fichier_final.replace('.csv', '_distances.csv')
            df_distances.to_csv(fichier_distances, index=False, sep=',', encoding='utf-8-sig')
            
            print(f"\n✅ Fichier avec distances créé : {fichier_distances}")
            fichier_final = fichier_distances
            
        except Exception as e:
            print(f"\n⚠️ Erreur lors du calcul des distances : {e}")
            print("Le fichier sans distances reste disponible.")
    
    # Résumé final
    print("\n" + "=" * 60)
    print("TRAITEMENT TERMINÉ !")
    print("=" * 60)
    print(f"📄 Fichier brut : {fichier_brut}")
    print(f"✨ Fichier final : {fichier_final}")
    print("=" * 60)
