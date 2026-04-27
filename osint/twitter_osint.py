#!/usr/bin/env python3
"""
Twitter/X OSINT Tool - Uso educativo en clase de OSINT universitaria
Técnicas: solo fuentes públicas y legales (no requiere credenciales de Twitter)
"""

import requests
import re
import json
import time
import sys
import urllib.parse
from datetime import datetime

# ──────────────────────────────────────────────
# Colores para terminal
# ──────────────────────────────────────────────
R = "\033[91m"; G = "\033[92m"; Y = "\033[93m"
B = "\033[94m"; M = "\033[95m"; C = "\033[96m"
W = "\033[0m";  BOLD = "\033[1m"

BANNER = f"""
{C}{BOLD}╔══════════════════════════════════════════════════════╗
║        Twitter OSINT Tool  - Clase OSINT Avanzado    ║
║        Solo fuentes públicas y legales               ║
╚══════════════════════════════════════════════════════╝{W}
"""

# ──────────────────────────────────────────────
# Plataformas donde buscar el mismo username
# ──────────────────────────────────────────────
USERNAME_PLATFORMS = {
    "GitHub":      "https://github.com/{u}",
    "GitLab":      "https://gitlab.com/{u}",
    "Instagram":   "https://www.instagram.com/{u}/",
    "Reddit":      "https://www.reddit.com/user/{u}",
    "LinkedIn":    "https://www.linkedin.com/in/{u}",
    "TikTok":      "https://www.tiktok.com/@{u}",
    "Pinterest":   "https://www.pinterest.com/{u}",
    "Twitch":      "https://www.twitch.tv/{u}",
    "YouTube":     "https://www.youtube.com/@{u}",
    "Medium":      "https://medium.com/@{u}",
    "Keybase":     "https://keybase.io/{u}",
    "HackerNews":  "https://news.ycombinator.com/user?id={u}",
    "Dev.to":      "https://dev.to/{u}",
    "Pastebin":    "https://pastebin.com/u/{u}",
    "Steam":       "https://steamcommunity.com/id/{u}",
    "Flickr":      "https://www.flickr.com/people/{u}",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0"
}


# ──────────────────────────────────────────────
# 1. PERFIL PÚBLICO DE TWITTER (sin API key)
# ──────────────────────────────────────────────
def get_twitter_profile(username: str) -> dict:
    """Obtiene datos públicos del perfil usando el endpoint nitter (instancia pública)."""
    print(f"\n{B}[*]{W} Consultando perfil Twitter de {BOLD}@{username}{W}")

    nitter_instances = [
        "https://nitter.net",
        "https://nitter.privacydev.net",
        "https://nitter.poast.org",
        "https://nitter.1d4.us",
    ]

    for instance in nitter_instances:
        try:
            url = f"{instance}/{username}"
            r = requests.get(url, headers=HEADERS, timeout=8)
            if r.status_code == 200 and "timeline" in r.text.lower():
                print(f"  {G}[+]{W} Instancia activa: {instance}")
                return parse_nitter_profile(r.text, username, instance)
        except Exception:
            continue

    # Fallback: intentar con Twitter directamente (solo metadatos OG)
    try:
        r = requests.get(
            f"https://twitter.com/{username}",
            headers=HEADERS, timeout=10, allow_redirects=True
        )
        return parse_twitter_og(r.text, username)
    except Exception as e:
        print(f"  {R}[-]{W} No se pudo obtener perfil: {e}")
        return {}


def parse_nitter_profile(html: str, username: str, instance: str) -> dict:
    data = {"username": username, "source": instance}

    name_m = re.search(r'<a class="profile-card-fullname"[^>]*>([^<]+)<', html)
    bio_m  = re.search(r'<p class="profile-bio"[^>]*>(.*?)</p>', html, re.DOTALL)
    loc_m  = re.search(r'class="profile-location"[^>]*>.*?<span>(.*?)</span>', html, re.DOTALL)
    web_m  = re.search(r'class="profile-website"[^>]*>.*?href="([^"]+)"', html, re.DOTALL)
    join_m = re.search(r'class="profile-joindate"[^>]*>.*?<span[^>]*title="([^"]+)"', html, re.DOTALL)
    tw_m   = re.search(r'"statnum"[^>]*>([^<]+)</span>\s*<span[^>]*>Tweets', html)
    fol_m  = re.search(r'"statnum"[^>]*>([^<]+)</span>\s*<span[^>]*>Following', html)
    flw_m  = re.search(r'"statnum"[^>]*>([^<]+)</span>\s*<span[^>]*>Followers', html)
    img_m  = re.search(r'<a class="profile-card-avatar"[^>]*href="([^"]+)"', html)

    if name_m: data["display_name"] = name_m.group(1).strip()
    if bio_m:  data["bio"] = re.sub(r"<[^>]+>", "", bio_m.group(1)).strip()
    if loc_m:  data["location"] = loc_m.group(1).strip()
    if web_m:  data["website"] = web_m.group(1).strip()
    if join_m: data["joined"] = join_m.group(1).strip()
    if tw_m:   data["tweets"] = tw_m.group(1).strip()
    if fol_m:  data["following"] = fol_m.group(1).strip()
    if flw_m:  data["followers"] = flw_m.group(1).strip()
    if img_m:  data["avatar_url"] = instance + img_m.group(1)

    return data


def parse_twitter_og(html: str, username: str) -> dict:
    data = {"username": username, "source": "twitter.com (OG tags)"}
    og_title = re.search(r'<meta property="og:title" content="([^"]+)"', html)
    og_desc  = re.search(r'<meta property="og:description" content="([^"]+)"', html)
    og_img   = re.search(r'<meta property="og:image" content="([^"]+)"', html)
    if og_title: data["display_name"] = og_title.group(1)
    if og_desc:  data["bio"]          = og_desc.group(1)
    if og_img:   data["avatar_url"]   = og_img.group(1)
    return data


# ──────────────────────────────────────────────
# 2. CROSS-PLATFORM USERNAME CHECK
# ──────────────────────────────────────────────
def check_username_everywhere(username: str) -> list:
    print(f"\n{B}[*]{W} Buscando username {BOLD}@{username}{W} en {len(USERNAME_PLATFORMS)} plataformas...")
    found = []

    for platform, url_tpl in USERNAME_PLATFORMS.items():
        url = url_tpl.format(u=username)
        try:
            r = requests.get(url, headers=HEADERS, timeout=6, allow_redirects=True)
            if r.status_code == 200 and username.lower() in r.url.lower():
                print(f"  {G}[+]{W} {platform:<14} {url}")
                found.append({"platform": platform, "url": url, "status": 200})
            else:
                print(f"  {R}[-]{W} {platform:<14} (HTTP {r.status_code})")
        except Exception:
            print(f"  {Y}[?]{W} {platform:<14} (timeout/error)")
        time.sleep(0.3)

    return found


# ──────────────────────────────────────────────
# 3. GITHUB: email en commits públicos
# ──────────────────────────────────────────────
def github_email_from_commits(username: str) -> list:
    """Los commits de GitHub exponen el email en la API pública."""
    print(f"\n{B}[*]{W} Buscando email en commits públicos de GitHub para {BOLD}{username}{W}")
    emails = []

    api_url = f"https://api.github.com/users/{username}/events/public"
    try:
        r = requests.get(api_url, headers={**HEADERS, "Accept": "application/vnd.github+json"}, timeout=10)
        if r.status_code == 404:
            print(f"  {R}[-]{W} Usuario no encontrado en GitHub")
            return []
        if r.status_code == 403:
            print(f"  {Y}[!]{W} Rate limit de GitHub alcanzado, espera unos minutos")
            return []

        events = r.json()
        for event in events:
            if event.get("type") == "PushEvent":
                for commit in event.get("payload", {}).get("commits", []):
                    author = commit.get("author", {})
                    email = author.get("email", "")
                    name  = author.get("name", "")
                    if email and "noreply" not in email and email not in emails:
                        print(f"  {G}[+]{W} Email encontrado en commit: {BOLD}{email}{W} (nombre: {name})")
                        emails.append(email)
    except Exception as e:
        print(f"  {R}[-]{W} Error consultando GitHub API: {e}")

    if not emails:
        print(f"  {Y}[?]{W} No se encontraron emails en commits recientes")

    return emails


# ──────────────────────────────────────────────
# 4. GOOGLE DORKS (genera URLs para abrir en navegador)
# ──────────────────────────────────────────────
def generate_google_dorks(username: str, display_name: str = "") -> list:
    print(f"\n{B}[*]{W} Google Dorks generados (ábrelos en el navegador):")
    queries = [
        f'"{username}" email',
        f'site:pastebin.com "{username}"',
        f'site:github.com "{username}" email',
        f'"{username}" "@gmail.com" OR "@hotmail.com" OR "@yahoo.com"',
        f'intext:"{username}" filetype:pdf OR filetype:doc',
    ]
    if display_name:
        queries += [
            f'"{display_name}" email',
            f'"{display_name}" site:linkedin.com',
            f'"{display_name}" "@gmail.com" OR "@hotmail.com"',
        ]

    dorks = []
    for q in queries:
        url = "https://www.google.com/search?q=" + urllib.parse.quote(q)
        print(f"  {C}[D]{W} {q}")
        print(f"       {url}\n")
        dorks.append({"query": q, "url": url})

    return dorks


# ──────────────────────────────────────────────
# 5. WAYBACK MACHINE - historial del perfil
# ──────────────────────────────────────────────
def wayback_check(username: str) -> list:
    print(f"\n{B}[*]{W} Consultando Wayback Machine para historial del perfil...")
    api = f"https://archive.org/wayback/available?url=twitter.com/{username}"
    snapshots = []
    try:
        r = requests.get(api, timeout=8)
        data = r.json()
        snap = data.get("archived_snapshots", {}).get("closest", {})
        if snap.get("available"):
            url = snap["url"]
            ts  = snap["timestamp"]
            print(f"  {G}[+]{W} Snapshot más cercano: {url}")
            print(f"       Fecha: {ts[:4]}-{ts[4:6]}-{ts[6:8]}")
            snapshots.append({"url": url, "timestamp": ts})

        # Lista de snapshots completa
        cdx_url = f"https://web.archive.org/cdx/search/cdx?url=twitter.com/{username}&output=json&limit=5&fl=timestamp,original&filter=statuscode:200"
        r2 = requests.get(cdx_url, timeout=8)
        results = r2.json()
        if len(results) > 1:
            print(f"  {G}[+]{W} Capturas históricas disponibles:")
            for row in results[1:]:
                ts2, orig = row
                wb_url = f"https://web.archive.org/web/{ts2}/{orig}"
                print(f"       {ts2[:4]}-{ts2[4:6]}-{ts2[6:8]} → {wb_url}")
                snapshots.append({"url": wb_url, "timestamp": ts2})
    except Exception as e:
        print(f"  {Y}[?]{W} Wayback Machine no disponible: {e}")

    return snapshots


# ──────────────────────────────────────────────
# 6. HUNTER.IO - búsqueda de email (si hay dominio)
# ──────────────────────────────────────────────
def check_hunter_io(domain: str) -> str:
    """Si el perfil tiene web personal, buscar emails asociados al dominio."""
    url = f"https://hunter.io/search?domain={domain}"
    print(f"\n{B}[*]{W} Hunter.io para dominio {BOLD}{domain}{W}:")
    print(f"  {C}[→]{W} Abre manualmente: {url}")
    return url


# ──────────────────────────────────────────────
# 7. REVERSE IMAGE SEARCH - URLs para avatar
# ──────────────────────────────────────────────
def reverse_image_links(avatar_url: str) -> list:
    if not avatar_url:
        return []
    print(f"\n{B}[*]{W} Reverse Image Search para avatar:")
    encoded = urllib.parse.quote(avatar_url)
    engines = [
        ("Google Images",  f"https://lens.google.com/uploadbyurl?url={encoded}"),
        ("Yandex Images",  f"https://yandex.com/images/search?rpt=imageview&url={encoded}"),
        ("TinEye",         f"https://tineye.com/search?url={encoded}"),
        ("Bing Images",    f"https://www.bing.com/images/search?view=detailv2&iss=sbi&q=imgurl:{encoded}"),
    ]
    for name, link in engines:
        print(f"  {C}[→]{W} {name}: {link}")
    return engines


# ──────────────────────────────────────────────
# REPORTE FINAL
# ──────────────────────────────────────────────
def print_report(profile: dict, found_platforms: list, emails: list, dorks: list, snapshots: list):
    print(f"\n{M}{BOLD}{'═'*60}")
    print(f"  REPORTE FINAL OSINT")
    print(f"{'═'*60}{W}")

    print(f"\n{BOLD}Perfil Twitter:{W}")
    for k, v in profile.items():
        print(f"  {C}{k:<16}{W}: {v}")

    if found_platforms:
        print(f"\n{BOLD}Plataformas encontradas ({len(found_platforms)}):{W}")
        for p in found_platforms:
            print(f"  {G}✓{W} {p['platform']}: {p['url']}")

    if emails:
        print(f"\n{BOLD}{G}Emails encontrados:{W}")
        for e in emails:
            print(f"  {G}★{W} {e}")
    else:
        print(f"\n{Y}[!]{W} No se encontraron emails automáticamente.")
        print(f"     Próximos pasos manuales:")
        print(f"     1. Revisar los Google Dorks generados")
        print(f"     2. Hacer reverse image search del avatar")
        print(f"     3. Buscar en Wayback Machine snapshots con bio antigua")
        print(f"     4. Buscar en Pastebin con el username")

    if snapshots:
        print(f"\n{BOLD}Historial Wayback Machine:{W}")
        for s in snapshots:
            ts = s["timestamp"]
            print(f"  {B}[{ts[:4]}-{ts[4:6]}-{ts[6:8]}]{W} {s['url']}")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_file = f"osint_report_{profile.get('username', 'unknown')}_{timestamp}.json"
    report_data = {
        "profile": profile,
        "platforms_found": found_platforms,
        "emails": emails,
        "dorks": dorks,
        "wayback_snapshots": snapshots,
        "generated_at": timestamp,
    }
    with open(report_file, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2, ensure_ascii=False)
    print(f"\n{G}[+]{W} Reporte guardado en: {BOLD}{report_file}{W}")


# ──────────────────────────────────────────────
# MAIN
# ──────────────────────────────────────────────
def main():
    print(BANNER)

    if len(sys.argv) < 2:
        username = input(f"{Y}Introduce el username de Twitter (sin @): {W}").strip().lstrip("@")
    else:
        username = sys.argv[1].lstrip("@")

    if not username:
        print(f"{R}[!]{W} Username vacío. Saliendo.")
        sys.exit(1)

    print(f"\n{BOLD}Objetivo: @{username}{W}")
    print(f"Iniciando análisis OSINT — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'─'*55}")

    # 1. Perfil Twitter
    profile = get_twitter_profile(username)

    # 2. Username en otras plataformas
    found_platforms = check_username_everywhere(username)

    # 3. Email desde commits GitHub (si el username coincide)
    emails = []
    github_found = any(p["platform"] == "GitHub" for p in found_platforms)
    if github_found:
        emails = github_email_from_commits(username)
    else:
        print(f"\n{Y}[!]{W} No se encontró cuenta GitHub con ese username, saltando búsqueda de commits.")

    # 4. Google Dorks
    display_name = profile.get("display_name", "")
    dorks = generate_google_dorks(username, display_name)

    # 5. Wayback Machine
    snapshots = wayback_check(username)

    # 6. Hunter.io si hay web en el perfil
    if profile.get("website"):
        domain = re.sub(r"https?://([^/]+).*", r"\1", profile["website"])
        check_hunter_io(domain)

    # 7. Reverse image search
    if profile.get("avatar_url"):
        reverse_image_links(profile["avatar_url"])

    # 8. Reporte
    print_report(profile, found_platforms, emails, dorks, snapshots)


if __name__ == "__main__":
    main()
