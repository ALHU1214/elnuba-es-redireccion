"""Genera la web mínima que hace que elnuba.es reenvíe a elnuba.com, página por página (13-dic-2026).

Por qué existe: el .com es el dominio principal y el servidor de redirecciones de Dinahosting no responde con
candado (https), así que el .es sigue apuntando a GitHub Pages y sirve estas páginas, que reenvían al momento.
Si se crea una página nueva en la web que ya estuvo en el .es, no hace falta añadirla: la 404 también reenvía.

Uso: python generar.py  (escribe en ./docs, que es lo que publica GitHub Pages)
"""

from pathlib import Path

DESTINO = "https://elnuba.com"
ORIGEN = "elnuba.es"
RUTAS = ["/", "/colegios/", "/empresas-y-organismos/", "/nosotros/", "/contacto/", "/aviso-legal/", "/privacidad/"]
# Direcciones de la web antigua (antes de la de AI MANGANELL) que Google aún tenía guardadas y que en el .com no
# existen: cada una lleva a su equivalente (14-dic-2026, visto en Search Console).
ANTIGUAS = {
    "/galería": "/",
    "/legal-policy": "/aviso-legal/",
    "/privacy-policy": "/privacidad/",
    "/cookie-policy": "/privacidad/",
}

PAGINA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ELNUBA está ahora en elnuba.com</title>
<script>location.replace({js})</script>
<meta http-equiv="refresh" content="0; url={url}">
<link rel="canonical" href="{url}">
</head>
<body>
<p>ELNUBA está ahora en <a href="{url}">elnuba.com</a>.</p>
</body>
</html>
"""


def escribir(archivo: Path, texto: str) -> None:
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(texto, encoding="utf-8", newline="\n")


def main() -> None:
    salida = Path(__file__).parent / "docs"
    for ruta in RUTAS:
        url = DESTINO + ruta
        pagina = PAGINA.format(url=url, js=f'"{url}" + location.search + location.hash')
        escribir(salida / ruta.strip("/") / "index.html", pagina)
    for vieja, nueva in ANTIGUAS.items():
        url = DESTINO + nueva
        escribir(salida / vieja.strip("/") / "index.html", PAGINA.format(url=url, js=f'"{url}" + location.hash'))
    # Cualquier otra dirección: se conserva la ruta (y las antiguas, por si llegan con otra forma, van a su sitio).
    mapa = ", ".join(f'"{v}": "{n}"' for v, n in ANTIGUAS.items())
    js = (
        f'(function(){{var m={{{mapa}}};var r=decodeURIComponent(location.pathname).normalize("NFC").replace(/\\/$/,"");'
        f'return m[r] ? "{DESTINO}" + m[r] + location.hash : "{DESTINO}" + location.pathname + location.search + location.hash}})()'
    )
    escribir(salida / "404.html", PAGINA.format(url=DESTINO + "/", js=js))
    escribir(salida / "CNAME", ORIGEN + "\n")
    escribir(salida / ".nojekyll", "")


if __name__ == "__main__":
    main()
