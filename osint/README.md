# Twitter OSINT Tool

Herramienta educativa para clase de OSINT avanzado. Solo usa fuentes públicas y legales.

## Instalación

```bash
cd osint
pip install -r requirements.txt
```

## Uso

```bash
python twitter_osint.py <username>
# Ejemplo:
python twitter_osint.py elonmusk
```

## Técnicas incluidas

| Técnica | Descripción |
|---|---|
| Perfil Twitter | Extrae bio, localización, web, avatar via Nitter |
| Cross-platform | Comprueba el username en 16 plataformas |
| GitHub commits | Extrae email del autor en commits públicos |
| Google Dorks | Genera queries avanzadas listas para buscar |
| Wayback Machine | Historial del perfil (bios antiguas con más datos) |
| Hunter.io | Link directo si hay dominio propio |
| Reverse Image | Links a 4 motores para buscar el avatar |

## Flujo de investigación manual complementario

1. **Avatar** → Yandex Image Search suele ser el más efectivo
2. **Bio con URL propia** → Hunter.io, WHOIS del dominio
3. **Username único** → Sherlock tool (`pip install sherlock-project`)
4. **Nombre real** → LinkedIn + PimEyes (face search)
5. **Email encontrado** → HaveIBeenPwned, DeHashed

## Herramientas externas recomendadas

- [Sherlock](https://github.com/sherlock-project/sherlock) - username en 300+ sitios
- [Maltego CE](https://www.maltego.com/) - grafo de relaciones
- [SpiderFoot](https://github.com/smicallef/spiderfoot) - automatización completa
- [theHarvester](https://github.com/laramies/theHarvester) - emails y subdominios
