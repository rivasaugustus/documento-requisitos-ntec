#!/usr/bin/env python3
"""Paleta e logos do documento, conforme o padrão visual (references/padrao-visual.md).

Quatro cores de marca com papel fixo (âncora, destaque, apoio, acento), fundos
claros e neutros tingidos com a cor da marca. Sem logo do cliente, usa a paleta
da Poli Júnior.

Uso direto, para conferir a paleta de uma logo antes de gerar o PDF:
    python paleta.py caminho/da/logo.png
"""
import base64
import colorsys
import io
import os
import sys

from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
LOGO_POLI = os.path.join(AQUI, "..", "assets", "logo-polijunior.png")

# Cores da logo da Poli Júnior: azul #004181 e laranja #FF9500.
PALETA_POLI = {
    "ancora": "#0B2747",
    "destaque": "#004181",
    "apoio": "#2F74C0",
    "acento": "#FF9500",
}


# ---------------------------------------------------------------- cor
def hex_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def rgb_hex(rgb):
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(c))) for c in rgb)


def luminancia(rgb):
    def canal(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (canal(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a, b):
    la, lb = sorted((luminancia(hex_rgb(a)), luminancia(hex_rgb(b))), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def hls(h):
    r, g, b = (c / 255 for c in hex_rgb(h))
    return colorsys.rgb_to_hls(r, g, b)


def de_hls(h, l, s):
    return rgb_hex(tuple(c * 255 for c in colorsys.hls_to_rgb(h, max(0, min(1, l)), max(0, min(1, s)))))


def misturar(cor, com, fracao_cor):
    a, b = hex_rgb(cor), hex_rgb(com)
    return rgb_hex(tuple(a[i] * fracao_cor + b[i] * (1 - fracao_cor) for i in range(3)))


def escurecer_ate(cor, fundo, minimo):
    """Escurece (ou clareia, se o fundo for escuro) até atingir o contraste mínimo."""
    h, l, s = hls(cor)
    claro = luminancia(hex_rgb(fundo)) < 0.2
    for _ in range(100):
        if contraste(cor, fundo) >= minimo:
            return cor
        l = l + 0.01 if claro else l - 0.01
        cor = de_hls(h, l, s)
    return cor


def distancia_matiz(a, b):
    d = abs(hls(a)[0] - hls(b)[0])
    return min(d, 1 - d) * 360


# ---------------------------------------------------------------- logo
def _sem_fundo(im):
    """Devolve RGBA com o fundo transparente (logos em JPG ou PNG sem alfa)."""
    im = im.convert("RGBA")
    alfa = im.getchannel("A")
    if alfa.getextrema()[0] < 250:
        return im
    w, h = im.size
    cantos = [im.getpixel(p)[:3] for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))]
    fundo = max(set(cantos), key=cantos.count)
    px = im.load()
    for y in range(h):
        for x in range(w):
            r, g, b, _ = px[x, y]
            d = max(abs(r - fundo[0]), abs(g - fundo[1]), abs(b - fundo[2]))
            # borda suave: até 24 de diferença some, de 24 a 80 vira semitransparente
            a = 0 if d < 24 else (255 if d > 80 else int((d - 24) / 56 * 255))
            px[x, y] = (r, g, b, a)
    return im


def carregar_logo(caminho):
    im = _sem_fundo(Image.open(caminho))
    bbox = im.getchannel("A").point(lambda a: 255 if a > 20 else 0).getbbox()
    return im.crop(bbox) if bbox else im


def logo_branca_data_uri(caminho, altura_px=360):
    """Logo inteira em branco (silhueta), recortada e em PNG base64, para a capa."""
    im = carregar_logo(caminho)
    branca = Image.new("RGBA", im.size, (255, 255, 255, 255))
    branca.putalpha(im.getchannel("A"))
    if branca.height > altura_px:
        branca = branca.resize((round(branca.width * altura_px / branca.height), altura_px), Image.LANCZOS)
    buf = io.BytesIO()
    branca.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(), branca.width / branca.height


# ---------------------------------------------------------------- paleta
def _pixels(im):
    pega = getattr(im, "get_flattened_data", None) or im.getdata
    return list(pega())


def cores_da_logo(caminho):
    """Cores cromáticas da logo, da mais frequente para a menos frequente.

    Agrupa por caixas de cor e junta as vizinhas; o contorno suavizado (antialias)
    tem poucos pixels e some no corte de 2%.
    """
    im = carregar_logo(caminho)
    im.thumbnail((400, 400))
    caixas = {}
    for r, g, b, a in _pixels(im):
        if a < 200:
            continue
        _, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        if not (0.08 < l < 0.93 and s > 0.22):
            continue
        k = (r // 20, g // 20, b // 20)
        c = caixas.setdefault(k, [0, 0, 0, 0])
        c[0] += 1; c[1] += r; c[2] += g; c[3] += b
    if sum(c[0] for c in caixas.values()) < 30:
        return []
    grupos = []  # [contagem, cor média]
    for n, r, g, b in sorted(caixas.values(), reverse=True):
        cor = (r / n, g / n, b / n)
        for grupo in grupos:
            if sum((cor[i] - grupo[1][i]) ** 2 for i in range(3)) ** 0.5 < 60:
                grupo[0] += n
                break
        else:
            grupos.append([n, cor])
    total = sum(g[0] for g in grupos)
    grupos.sort(key=lambda g: -g[0])
    return [rgb_hex(g[1]) for g in grupos if g[0] / total >= 0.02]


def paleta_da_logo(caminho):
    """Devolve (paleta, avisos). Avisos dizem quando vale o CN conferir."""
    avisos = []
    cores = cores_da_logo(caminho)
    if not cores:
        avisos.append("logo sem cor (preta, branca ou cinza): usada a paleta da Poli Júnior; "
                      "passe as cores da marca em 'cores:' no front matter se o cliente tiver")
        return dict(PALETA_POLI), avisos

    principal = cores[0]
    destaque = escurecer_ate(principal, "#FFFFFF", 4.5)

    escuras = sorted(cores, key=lambda c: luminancia(hex_rgb(c)))
    if contraste(escuras[0], "#FFFFFF") >= 7:
        ancora = escurecer_ate(escuras[0], "#FFFFFF", 10)
    else:
        h, l, s = hls(destaque)
        ancora = escurecer_ate(de_hls(h, l, min(s, 0.75)), "#FFFFFF", 11)
    if ancora == destaque:
        h, l, s = hls(destaque)
        ancora = escurecer_ate(de_hls(h, l - 0.1, s), "#FFFFFF", 12)

    outras = [c for c in cores if c != principal]
    contrastantes = sorted(
        (c for c in outras if distancia_matiz(c, destaque) >= 40 and hls(c)[2] > 0.35),
        key=lambda c: -distancia_matiz(c, destaque),
    )
    if contrastantes:
        acento = contrastantes[0]
    else:
        h, l, s = hls(destaque)
        acento = de_hls(h, 0.68, min(1, s + 0.1))
        avisos.append("logo de uma cor só: o acento é uma versão clara do destaque")

    vizinhas = [c for c in outras if c != acento and distancia_matiz(c, destaque) < 40]
    if vizinhas:
        apoio = vizinhas[0]
    else:
        apoio = misturar(destaque, "#FFFFFF", 0.68)

    return {"ancora": ancora, "destaque": destaque, "apoio": apoio, "acento": acento}, avisos


def completar(p):
    """Acrescenta fundos claros, neutros tingidos e as variações da capa."""
    h, _, _ = hls(p["destaque"])
    p = dict(p)
    p["texto"] = de_hls(h, 0.15, 0.28)
    p["texto2"] = de_hls(h, 0.34, 0.15)
    p["linha"] = de_hls(h, 0.88, 0.22)
    p["fundo_suave"] = de_hls(h, 0.965, 0.30)
    p["destaque_claro"] = misturar(p["destaque"], "#FFFFFF", 0.11)
    p["apoio_claro"] = misturar(p["apoio"], "#FFFFFF", 0.10)
    p["acento_claro"] = misturar(p["acento"], "#FFFFFF", 0.12)
    p["acento_texto"] = escurecer_ate(p["acento"], "#FFFFFF", 4.5)
    # na capa: rótulo em acento e textos em tom claro, legíveis sobre a âncora
    p["acento_capa"] = escurecer_ate(p["acento"], p["ancora"], 4.5)
    p["capa_claro"] = misturar(p["destaque"], "#FFFFFF", 0.18)
    return p


def montar_paleta(logo_cliente=None, cores=None):
    avisos = []
    if logo_cliente:
        base, avisos = paleta_da_logo(logo_cliente)
    else:
        base = dict(PALETA_POLI)
    for papel, valor in (cores or {}).items():
        base[papel] = valor
    if contraste(base["ancora"], "#FFFFFF") < 7:
        base["ancora"] = escurecer_ate(base["ancora"], "#FFFFFF", 9)
        avisos.append("âncora escurecida para o texto branco da capa ficar legível")
    return completar(base), avisos


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Uso: python paleta.py logo.png")
    paleta, avisos = montar_paleta(sys.argv[1])
    for papel in ("ancora", "destaque", "apoio", "acento"):
        print(f"{papel:9s} {paleta[papel]}  contraste com branco {contraste(paleta[papel], '#FFFFFF'):.1f}")
    for a in avisos:
        print("Aviso:", a)
