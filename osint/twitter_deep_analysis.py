#!/usr/bin/env python3
"""
Twitter Deep Content Analyzer - Clase OSINT Avanzado
Extrae tweets, seguidores, seguidos y analiza el contenido para OSINT.
Usa Nitter (frontend público) - no requiere API key ni cuenta de Twitter.
"""

import requests
import re
import json
import time
import sys
import urllib.parse
from datetime import datetime
from collections import Counter

R = "\033[91m"; G = "\033[92m"; Y = "\033[93m"
B = "\033[94m"; M = "\033[95m"; C = "\033[96m"
W = "\033[0m";  BOLD = "\033[1m"

BANNER = f"""
{M}{BOLD}╔══════════════════════════════════════════════════════════╗
║     Twitter Deep Content Analyzer - OSINT Avanzado      ║
║     Tweets · Seguidores · Seguidos · Análisis PII        ║
╚══════════════════════════════════════════════════════════╝{W}
"""

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0",
    "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
}

# Instancias Nitter a probar en orden
NITTER_INSTANCES = [
    "https://nitter.privacydev.net",
    "https://nitter.poast.org",
    "https://nitter.1d4.us",
    "https://nitter.net",
    "https://nitter.cz",
    "https://nitter.unixfox.eu",
]

# ─────────────────────────────────────────────
# Patrones para detectar PII en texto
# ─────────────────────────────────────────────
PII_PATTERNS = {
    "email":    r'\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b',
    "telefono": r'(?:\+34|0034|34)?[\s\-]?[6789]\d{2}[\s\-]?\d{3}[\s\-]?\d{3}',
    "tel_intl": r'\+\d{1,3}[\s\-]?\(?\d{1,4}\)?[\s\-]?\d{3,4}[\s\-]?\d{3,4}',
    "dni":      r'\b\d{8}[A-HJ-NP-TV-Z]\b',
    "iban":     r'\bES\d{2}[\s]?\d{4}[\s]?\d{4}[\s]?\d{4}[\s]?\d{4}[\s]?\d{4}\b',
    "ip":       r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
    "url":      r'https?://[^\s<>"]+',
    "coordenadas": r'-?\d{1,3}\.\d{4,},\s*-?\d{1,3}\.\d{4,}',
}

# Palabras clave que pueden revelar información personal
INFO_KEYWORDS = [
    "trabajo", "trabajo en", "vivo en", "soy de", "estudio en",
    "universidad", "trabajo", "empresa", "calle", "dirección",
    "cumpleaños", "años", "nací", "soy", "me llamo", "mi nombre",
    "mi correo", "mi email", "contacto", "whatsapp", "telegram",
    "work", "live in", "study at", "birthday", "born", "my name",
    "email me", "contact", "i am from", "i work at",
]


# ─────────────────────────────────────────────
# Selección de instancia Nitter activa
# ─────────────────────────────────────────────
def find_nitter_instance() -> str | None:
    print(f"{B}[*]{W} Buscando instancia Nitter activa...")
    for instance in NITTER_INSTANCES:
        try:
            r = requests.get(instance, headers=HEADERS, timeout=6)
            if r.status_code == 200:
                print(f"  {G}[+]{W} Usando: {instance}")
                return instance
        except Exception:
            continue
    print(f"  {R}[-]{W} Ninguna instancia Nitter disponible")
    return None


# ─────────────────────────────────────────────
# 1. EXTRACCIÓN DE TWEETS (paginado)
# ─────────────────────────────────────────────
def extract_tweets(username: str, instance: str, max_pages: int = 10) -> list:
    print(f"\n{B}[*]{W} Extrayendo tweets de {BOLD}@{username}{W} (máx. {max_pages} páginas)...")
    tweets = []
    cursor = None
    page = 0

    while page < max_pages:
        url = f"{instance}/{username}"
        if cursor:
            url += f"?cursor={urllib.parse.quote(cursor)}"

        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            if r.status_code != 200:
                print(f"  {R}[-]{W} HTTP {r.status_code} en página {page + 1}")
                break

            page_tweets = parse_tweets_from_html(r.text)
            if not page_tweets:
                print(f"  {Y}[!]{W} Sin más tweets en página {page + 1}")
                break

            tweets.extend(page_tweets)
            print(f"  {G}[+]{W} Página {page + 1}: {len(page_tweets)} tweets (total: {len(tweets)})")

            # Buscar cursor de paginación
            cursor_m = re.search(r'href="/[^"]+\?cursor=([^"&]+)"[^>]*>.*?Load more', r.text, re.DOTALL)
            if cursor_m:
                cursor = urllib.parse.unquote(cursor_m.group(1))
            else:
                print(f"  {Y}[!]{W} No hay más páginas")
                break

            page += 1
            time.sleep(1.5)  # Respetar el servidor

        except Exception as e:
            print(f"  {R}[-]{W} Error en página {page + 1}: {e}")
            break

    print(f"  {G}[✓]{W} Total tweets extraídos: {BOLD}{len(tweets)}{W}")
    return tweets


def parse_tweets_from_html(html: str) -> list:
    tweets = []
    # Cada tweet está en un div.timeline-item
    items = re.findall(
        r'<div class="timeline-item[^"]*">(.*?)</div>\s*</div>\s*</div>',
        html, re.DOTALL
    )

    for item in items:
        tweet = {}

        # Texto del tweet
        content_m = re.search(r'<div class="tweet-content[^"]*">(.*?)</div>', item, re.DOTALL)
        if content_m:
            raw = content_m.group(1)
            tweet["text"] = re.sub(r"<[^>]+>", " ", raw).strip()
            tweet["text"] = re.sub(r"\s+", " ", tweet["text"])

        # Fecha
        date_m = re.search(r'<span class="tweet-date"[^>]*><a[^>]*title="([^"]+)"', item)
        if date_m:
            tweet["date"] = date_m.group(1)

        # Stats: replies, retweets, likes
        stats_m = re.findall(r'<span class="tweet-stat"[^>]*>.*?<span[^>]*>(\d+)</span>', item, re.DOTALL)
        if len(stats_m) >= 3:
            tweet["replies"]  = stats_m[0]
            tweet["retweets"] = stats_m[1]
            tweet["likes"]    = stats_m[2]

        # Link del tweet
        link_m = re.search(r'<a class="tweet-link" href="(/[^"]+)"', item)
        if link_m:
            tweet["url"] = "https://twitter.com" + link_m.group(1).replace(
                f"/{link_m.group(1).split('/')[1]}/", f"/{link_m.group(1).split('/')[1]}/"
            )

        # Imágenes adjuntas
        imgs = re.findall(r'<img[^>]*src="([^"]*pic\.twitter[^"]*|[^"]*pbs\.twimg[^"]*)"', item)
        if imgs:
            tweet["images"] = imgs

        if tweet.get("text"):
            tweets.append(tweet)

    return tweets


# ─────────────────────────────────────────────
# 2. EXTRACCIÓN DE SEGUIDORES / SEGUIDOS
# ─────────────────────────────────────────────
def extract_follow_list(username: str, instance: str, list_type: str = "followers", max_pages: int = 5) -> list:
    endpoint = "followers" if list_type == "followers" else "following"
    label = "seguidores" if list_type == "followers" else "seguidos"
    print(f"\n{B}[*]{W} Extrayendo {label} de {BOLD}@{username}{W}...")

    users = []
    cursor = None
    page = 0

    while page < max_pages:
        url = f"{instance}/{username}/{endpoint}"
        if cursor:
            url += f"?cursor={urllib.parse.quote(cursor)}"

        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            if r.status_code == 403 or "Protected" in r.text:
                print(f"  {Y}[!]{W} Lista de {label} protegida o no disponible en Nitter")
                break
            if r.status_code != 200:
                print(f"  {R}[-]{W} HTTP {r.status_code}")
                break

            page_users = parse_user_cards(r.text)
            if not page_users:
                print(f"  {Y}[!]{W} Sin más {label} en página {page + 1}")
                break

            users.extend(page_users)
            print(f"  {G}[+]{W} Página {page + 1}: {len(page_users)} {label} (total: {len(users)})")

            cursor_m = re.search(r'href="[^"]+\?cursor=([^"&]+)"[^>]*>.*?Load more', r.text, re.DOTALL)
            if cursor_m:
                cursor = urllib.parse.unquote(cursor_m.group(1))
            else:
                break

            page += 1
            time.sleep(1.5)

        except Exception as e:
            print(f"  {R}[-]{W} Error: {e}")
            break

    print(f"  {G}[✓]{W} Total {label}: {BOLD}{len(users)}{W}")
    return users


def parse_user_cards(html: str) -> list:
    users = []
    cards = re.findall(r'<div class="timeline-item[^"]*">.*?<a class="fullname"[^>]*href="/([^"]+)"[^>]*>([^<]+)</a>.*?<a class="username"[^>]*>@([^<]+)</a>(.*?)</div>\s*</div>', html, re.DOTALL)

    for match in cards:
        handle, fullname, username, rest = match
        user = {
            "username": username.strip(),
            "display_name": fullname.strip(),
            "profile_url": f"https://twitter.com/{handle.strip()}",
        }
        bio_m = re.search(r'<p class="tweet-content[^"]*">(.*?)</p>', rest, re.DOTALL)
        if bio_m:
            user["bio"] = re.sub(r"<[^>]+>", "", bio_m.group(1)).strip()
        users.append(user)

    # Método alternativo si el primero no captura nada
    if not users:
        handles = re.findall(r'<a class="fullname"[^>]*href="/([^"]+)"[^>]*>([^<]+)</a>', html)
        for handle, name in handles:
            users.append({
                "username": handle.strip().lstrip("@"),
                "display_name": name.strip(),
                "profile_url": f"https://twitter.com/{handle.strip()}",
            })

    return users


# ─────────────────────────────────────────────
# 3. ANÁLISIS DE CONTENIDO
# ─────────────────────────────────────────────
def analyze_tweets(tweets: list, username: str) -> dict:
    print(f"\n{B}[*]{W} Analizando {len(tweets)} tweets...")
    analysis = {
        "total_tweets": len(tweets),
        "pii_encontrada": {},
        "menciones": [],
        "hashtags": [],
        "urls_externas": [],
        "palabras_frecuentes": [],
        "patron_horario": {},
        "tweets_con_info_personal": [],
        "idiomas_detectados": [],
    }

    all_text = ""
    mentions_counter = Counter()
    hashtags_counter = Counter()
    urls = []
    hours = Counter()
    pii_found = {k: set() for k in PII_PATTERNS}
    personal_tweets = []

    for tweet in tweets:
        text = tweet.get("text", "")
        if not text:
            continue
        all_text += " " + text

        # Menciones
        for mention in re.findall(r"@(\w+)", text):
            if mention.lower() != username.lower():
                mentions_counter[mention] += 1

        # Hashtags
        for tag in re.findall(r"#(\w+)", text):
            hashtags_counter[tag] += 1

        # URLs
        for url in re.findall(PII_PATTERNS["url"], text):
            if "twitter.com" not in url and "t.co" not in url:
                urls.append(url)

        # Hora de publicación → inferir zona horaria
        date_str = tweet.get("date", "")
        hour_m = re.search(r"(\d{1,2}):(\d{2})\s*(AM|PM)?", date_str, re.IGNORECASE)
        if hour_m:
            h = int(hour_m.group(1))
            if hour_m.group(3) and hour_m.group(3).upper() == "PM" and h != 12:
                h += 12
            hours[h] += 1

        # Búsqueda de PII
        for pii_type, pattern in PII_PATTERNS.items():
            if pii_type == "url":
                continue
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                pii_found[pii_type].add(match)
                personal_tweets.append({
                    "tipo": pii_type,
                    "valor": match,
                    "tweet": text[:200],
                    "fecha": tweet.get("date", ""),
                })
                print(f"  {G}[!!! PII]{W} {pii_type.upper()}: {BOLD}{match}{W}")
                print(f"         Tweet: {text[:120]}...")

        # Keywords de información personal
        text_lower = text.lower()
        for kw in INFO_KEYWORDS:
            if kw in text_lower:
                personal_tweets.append({
                    "tipo": "keyword_personal",
                    "valor": kw,
                    "tweet": text[:200],
                    "fecha": tweet.get("date", ""),
                })
                break

    # Palabras frecuentes (sin stopwords)
    stopwords = {"de", "la", "el", "en", "y", "a", "que", "es", "se", "no", "un", "una",
                 "por", "con", "para", "lo", "las", "los", "del", "al", "más", "pero",
                 "the", "is", "in", "it", "of", "and", "to", "a", "i", "that", "was",
                 "he", "she", "they", "we", "you", "be", "have", "do", "this", "are",
                 "rt", "https", "http", "me", "mi", "su", "tu", "si", "le", "les"}
    words = re.findall(r'\b[a-záéíóúüñA-ZÁÉÍÓÚÜÑ]{4,}\b', all_text.lower())
    word_freq = Counter(w for w in words if w not in stopwords)

    # Patrón horario → inferir zona horaria
    if hours:
        peak_hour = hours.most_common(1)[0][0]
        analysis["patron_horario"] = {
            "hora_pico": peak_hour,
            "distribucion": dict(sorted(hours.items())),
            "nota": f"Si publica mayormente a las {peak_hour}h, puede inferirse su zona horaria",
        }
        print(f"  {G}[+]{W} Hora de publicación más frecuente: {BOLD}{peak_hour}:00h{W}")
        print(f"       (útil para inferir zona horaria / rutina diaria)")

    # Consolidar resultados
    for pii_type, values in pii_found.items():
        if values:
            analysis["pii_encontrada"][pii_type] = list(values)

    analysis["menciones"]           = [{"usuario": u, "veces": c} for u, c in mentions_counter.most_common(20)]
    analysis["hashtags"]             = [{"tag": t, "veces": c} for t, c in hashtags_counter.most_common(20)]
    analysis["urls_externas"]        = list(set(urls))[:30]
    analysis["palabras_frecuentes"]  = [{"palabra": w, "veces": c} for w, c in word_freq.most_common(30)]
    analysis["tweets_con_info_personal"] = personal_tweets

    return analysis


# ─────────────────────────────────────────────
# 4. ANÁLISIS DE RED SOCIAL (seguidores/seguidos)
# ─────────────────────────────────────────────
def analyze_network(followers: list, following: list) -> dict:
    print(f"\n{B}[*]{W} Analizando red social...")
    analysis = {}

    followers_set = {u["username"].lower() for u in followers}
    following_set  = {u["username"].lower() for u in following}

    mutual = followers_set & following_set
    only_follows = following_set - followers_set
    only_followed = followers_set - following_set

    analysis["total_seguidores"] = len(followers)
    analysis["total_seguidos"]   = len(following)
    analysis["mutuos"]           = len(mutual)
    analysis["solo_sigue"]       = len(only_follows)
    analysis["solo_seguidor"]    = len(only_followed)

    if mutual:
        print(f"  {G}[+]{W} Contactos mutuos (relación bidireccional): {BOLD}{len(mutual)}{W}")
        for u in list(mutual)[:10]:
            print(f"       @{u}")
        if len(mutual) > 10:
            print(f"       ... y {len(mutual) - 10} más")

    analysis["lista_mutuos"] = list(mutual)

    return analysis


# ─────────────────────────────────────────────
# IMPRIMIR RESUMEN
# ─────────────────────────────────────────────
def print_summary(username: str, tweets: list, content_analysis: dict, network_analysis: dict):
    print(f"\n{M}{BOLD}{'═'*65}")
    print(f"  ANÁLISIS COMPLETO: @{username}")
    print(f"{'═'*65}{W}")

    print(f"\n{BOLD}Contenido:{W}")
    print(f"  Total tweets analizados : {content_analysis['total_tweets']}")

    if content_analysis["pii_encontrada"]:
        print(f"\n  {G}{BOLD}PII ENCONTRADA EN TWEETS:{W}")
        for tipo, valores in content_analysis["pii_encontrada"].items():
            for v in valores:
                print(f"    {G}★{W} [{tipo.upper()}] {BOLD}{v}{W}")
    else:
        print(f"\n  {Y}[!]{W} No se detectó PII directa en los tweets.")

    if content_analysis["menciones"]:
        print(f"\n  {BOLD}Top menciones:{W}")
        for m in content_analysis["menciones"][:5]:
            print(f"    @{m['usuario']} ({m['veces']} veces)")

    if content_analysis["hashtags"]:
        print(f"\n  {BOLD}Top hashtags:{W}")
        for h in content_analysis["hashtags"][:5]:
            print(f"    #{h['tag']} ({h['veces']} veces)")

    if content_analysis["patron_horario"]:
        ph = content_analysis["patron_horario"]
        print(f"\n  {BOLD}Patrón horario:{W}")
        print(f"    Hora pico: {ph['hora_pico']}:00h")
        print(f"    {ph['nota']}")

    if content_analysis["urls_externas"]:
        print(f"\n  {BOLD}URLs externas encontradas:{W}")
        for url in content_analysis["urls_externas"][:5]:
            print(f"    {C}{url}{W}")
        if len(content_analysis["urls_externas"]) > 5:
            print(f"    ... y {len(content_analysis['urls_externas']) - 5} más (ver JSON)")

    if network_analysis:
        print(f"\n{BOLD}Red social:{W}")
        print(f"  Seguidores analizados : {network_analysis.get('total_seguidores', 0)}")
        print(f"  Seguidos analizados   : {network_analysis.get('total_seguidos', 0)}")
        print(f"  Contactos mutuos      : {network_analysis.get('mutuos', 0)}")

    if content_analysis["palabras_frecuentes"]:
        top_words = [w["palabra"] for w in content_analysis["palabras_frecuentes"][:15]]
        print(f"\n  {BOLD}Palabras más usadas:{W} {', '.join(top_words)}")


# ─────────────────────────────────────────────
# GUARDAR REPORTE
# ─────────────────────────────────────────────
def save_report(username: str, tweets: list, followers: list, following: list,
                content_analysis: dict, network_analysis: dict):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"deep_osint_{username}_{timestamp}.json"

    report = {
        "target": username,
        "generated_at": timestamp,
        "tweets": tweets,
        "followers": followers,
        "following": following,
        "content_analysis": content_analysis,
        "network_analysis": network_analysis,
    }

    # Serializar sets si los hubiera
    def default_serializer(obj):
        if isinstance(obj, set):
            return list(obj)
        raise TypeError(f"Object of type {type(obj)} is not JSON serializable")

    with open(filename, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=default_serializer)

    # También guardar tweets en texto plano para lectura rápida
    txt_file = f"tweets_{username}_{timestamp}.txt"
    with open(txt_file, "w", encoding="utf-8") as f:
        f.write(f"TWEETS DE @{username} — Extraídos el {timestamp}\n")
        f.write("=" * 60 + "\n\n")
        for i, t in enumerate(tweets, 1):
            f.write(f"[{i}] {t.get('date', 'sin fecha')}\n")
            f.write(f"{t.get('text', '')}\n")
            if t.get("likes"):
                f.write(f"❤ {t.get('likes', 0)}  🔁 {t.get('retweets', 0)}  💬 {t.get('replies', 0)}\n")
            f.write("\n" + "-" * 40 + "\n\n")

    print(f"\n{G}[+]{W} Reporte JSON guardado : {BOLD}{filename}{W}")
    print(f"{G}[+]{W} Tweets en texto plano  : {BOLD}{txt_file}{W}")
    return filename, txt_file


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
def main():
    print(BANNER)

    if len(sys.argv) < 2:
        username = input(f"{Y}Username objetivo (sin @): {W}").strip().lstrip("@")
    else:
        username = sys.argv[1].lstrip("@")

    max_tweet_pages = 5
    max_follow_pages = 3

    if len(sys.argv) >= 3:
        try:
            max_tweet_pages = int(sys.argv[2])
        except ValueError:
            pass

    if not username:
        print(f"{R}[!]{W} Username vacío.")
        sys.exit(1)

    print(f"\n{BOLD}Objetivo: @{username}{W}")
    print(f"Páginas de tweets   : {max_tweet_pages} (~{max_tweet_pages * 20} tweets)")
    print(f"Páginas de follows  : {max_follow_pages} (~{max_follow_pages * 20} usuarios)")
    print(f"{'─'*60}\n")

    # Seleccionar instancia Nitter
    instance = find_nitter_instance()
    if not instance:
        print(f"{R}[!]{W} No hay instancias Nitter disponibles. Inténtalo más tarde.")
        sys.exit(1)

    # Extraer tweets
    tweets = extract_tweets(username, instance, max_pages=max_tweet_pages)

    # Extraer seguidores y seguidos
    followers = extract_follow_list(username, instance, "followers", max_follow_pages)
    following = extract_follow_list(username, instance, "following", max_follow_pages)

    # Analizar contenido
    content_analysis = analyze_tweets(tweets, username)

    # Analizar red
    network_analysis = {}
    if followers or following:
        network_analysis = analyze_network(followers, following)

    # Resumen en pantalla
    print_summary(username, tweets, content_analysis, network_analysis)

    # Guardar reporte completo
    save_report(username, tweets, followers, following, content_analysis, network_analysis)

    print(f"\n{M}{BOLD}Análisis completado.{W}")
    print(f"Revisa el archivo JSON para el dataset completo.")


if __name__ == "__main__":
    main()
