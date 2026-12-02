#!/usr/bin/env python3
"""Gera o PDF "[Requisitos] {projeto}" a partir do markdown restrito da skill.

Monta um HTML no padrão visual dos documentos do NTec (capa na cor âncora do
cliente com as logos do cliente e da Poli Júnior, miolo branco, rodapé com
página n / total) e converte em PDF pelo Chrome headless.

Uso:
    python gerar_pdf.py conteudo.md [--saida PASTA] [--forcar]

Sem --saida, usa /mnt/user-data/outputs se ela existir (claude.ai); senão, a
pasta do markdown. O HTML e as prévias das páginas (PNG) ficam ao lado do
markdown, para conferência.

Códigos de saída: 2 marcador interno · 3 sintaxe fora do dialeto ·
4 Chrome não encontrado (o HTML fica pronto) · 5 logo do cliente ausente ou não encontrada.
"""
import argparse
import datetime
import glob
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.normpath(os.path.join(AQUI, "..", "assets"))
sys.path.insert(0, AQUI)
import paleta as pal  # noqa: E402

LIMITE_PAGINAS = 10  # sem contar a capa
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]

# Marcadores internos que nunca podem chegar a um anexo de contrato.
MARCADORES_PROIBIDOS = [
    (r"⚠", "símbolo de alerta"),
    (r"(?i)\ba confirmar\b", "'a confirmar'"),
    # Tags de fonte do chat ([Fathom · ...], [Granola · ...], [transcrição · ...],
    # [chat], [doc: ...]) e as da validação técnica ([AT ...], [Aprof ...]).
    (r"(?i)\[(?:Fathom|Granola|transcri|chat\]|doc:|AT\b|Aprof)", "tag de fonte"),
    # Sensível a maiúsculas de propósito: "Todo usuário" é palavra comum.
    (r"\bTODO\b|\bTBD\b", "pendência (TODO/TBD)"),
]

# Sintaxe fora do dialeto. Não há --forcar para isto: asterisco, barra ou
# cerquilha literal num anexo de contrato nunca é o que se quer.
SINTAXE_FORA_DO_DIALETO = [
    (r"^#{4,}", "título com 4+ '#': o dialeto vai até '###'"),
    (r"^#+[^#\s]", "título sem espaço depois de '#'"),
    (r"^[*+]\s", "item com '*' ou '+': use '- '"),
    (r"^\d+[.)]\s", "lista numerada: use '- ' (as Exclusões são numeradas sozinhas)"),
    (r"^\|", "tabela: não suportada"),
    (r"^>", "citação com '>': escreva como parágrafo"),
    (r"^(-{3,}|\*{3,}|_{3,})\s*$", "linha horizontal: não suportada"),
    (r"`", "crase ou bloco de código: não suportado"),
    (r"\[[^\]]*\]\([^)]*\)", "link markdown: não suportado"),
    (r"<[A-Za-z/][^>]*>", "tag HTML: não suportada"),
    (r"(^|[\s(])_[^_\s][^_]*_(?=$|[\s).,;:!?])", "itálico com '_': não suportado"),
]

TAGS = {
    "A(cli)D": "acd",
    "SID": "sid",
    "Hardcoded": "hard",
}
CLAUSULAS_FIXAS = ("integrações não citadas", "funcionalidades não descritas")


# ------------------------------------------------------------------ leitura
def ler_markdown(caminho):
    texto = open(caminho, encoding="utf-8").read()
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", texto, re.S)
    if not m:
        sys.exit("Erro: o markdown precisa começar com front matter (projeto, subtitulo, cliente).")
    meta = {}
    for linha in m.group(1).splitlines():
        if ":" in linha:
            k, v = linha.split(":", 1)
            meta[k.strip().lower()] = v.strip().strip('"').strip("'")
    for chave in ("projeto", "subtitulo"):
        if not meta.get(chave):
            sys.exit(f"Erro: front matter sem '{chave}'.")
    meta.setdefault("cliente", meta["projeto"])
    if not meta["cliente"]:
        meta["cliente"] = meta["projeto"]
    return meta, texto[m.end():], texto[:m.end()].count("\n")


def checar_marcadores(corpo, inicio):
    achados = []
    for n, linha in enumerate(corpo.splitlines(), inicio):
        for padrao, nome in MARCADORES_PROIBIDOS:
            if re.search(padrao, linha):
                achados.append(f"  linha {n}: {nome} → {linha.strip()[:90]}")
    return achados


def checar_dialeto(corpo, inicio):
    erros = []
    for n, linha in enumerate(corpo.splitlines(), inicio):
        if not linha.strip():
            continue
        if linha[0] in " \t" and not re.match(r"^(\t| {2,})- ", linha):
            erros.append(f"  linha {n}: linha indentada que não é sub-item ('  - ') → {linha.strip()[:80]}")
            continue
        conteudo = linha.strip()
        for padrao, nome in SINTAXE_FORA_DO_DIALETO:
            if re.search(padrao, conteudo):
                erros.append(f"  linha {n}: {nome} → {conteudo[:80]}")
        if conteudo.count("**") % 2:
            erros.append(f"  linha {n}: '**' sem par → {conteudo[:80]}")
        elif "*" in re.sub(r"\*\*[^*]+\*\*", "", conteudo):
            erros.append(f"  linha {n}: asterisco solto (itálico não é suportado) → {conteudo[:80]}")
    return erros


def ler_cores(valor):
    """'destaque=#007A9E, acento=#C3CC25' → dict. Papéis: ancora, destaque, apoio, acento."""
    cores = {}
    for parte in (valor or "").split(","):
        if "=" in parte:
            k, v = (x.strip() for x in parte.split("=", 1))
            k = k.lower().replace("â", "a")
            if k in ("ancora", "destaque", "apoio", "acento") and re.fullmatch(r"#?[0-9A-Fa-f]{6}", v):
                cores[k] = "#" + v.lstrip("#").upper()
    return cores


# ------------------------------------------------------------------ HTML
def inline(texto):
    t = html.escape(texto, quote=False)
    return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)


def dividir_numero(titulo):
    m = re.match(r"^(\d+(?:\.\d+)*)\.?\s+(.*)$", titulo)
    return (m.group(1), m.group(2)) if m else ("", titulo)


def ancora_id(num, titulo):
    base = num or re.sub(r"\W+", "-", titulo.lower())
    return "s-" + base.replace(".", "-")


def render_item(texto, subs):
    m = re.match(r"^\*\*(A\(cli\)D|SID|Hardcoded|RN-\d+)\*\*\s*(.*)$", texto)
    if m:
        tag, resto = m.group(1), m.group(2)
        classe = "rn" if tag.startswith("RN-") else TAGS[tag]
        cab = f'<span class="etiqueta {classe}">{html.escape(tag)}</span>'
        li_classe = ""
    else:
        resto, cab, li_classe = texto, "", "sem-tag"
    corpo = inline(resto)
    if subs:
        linhas = []
        for s in subs:
            ms = re.match(r"^\*\*([^*]+?):?\*\*:?\s*(.*)$", s)
            if ms:
                linhas.append(f'<div class="linha"><b>{inline(ms.group(1))}</b><span>{inline(ms.group(2))}</span></div>')
            else:
                linhas.append(f'<div class="linha sem-rotulo"><span>{inline(s)}</span></div>')
        corpo += f'<div class="detalhe">{"".join(linhas)}</div>'
        li_classe = (li_classe + " com-sub").strip()
    classe_attr = f' class="{li_classe}"' if li_classe else ""
    return f"<li{classe_attr}>{cab}<div class=\"corpo-item\">{corpo}</div></li>"


def render_lista(itens, modo):
    if modo == "notas":
        partes = []
        for texto, _ in itens:
            limpo = texto.replace("**", "")
            termo, _, defin = limpo.partition(":")
            partes.append(f'<dt><span class="etiqueta">{html.escape(termo.strip())}</span></dt>'
                          f"<dd>{inline(defin.strip())}</dd>")
        return f'<dl class="notas">{"".join(partes)}</dl>'
    if modo == "exclusoes":
        normais, fixas = [], []
        for texto, subs in itens:
            titulo = re.match(r"^\*\*([^*]+)\*\*", texto)
            alvo = fixas if titulo and titulo.group(1).strip().lower().startswith(CLAUSULAS_FIXAS) else normais
            alvo.append(f"<li><div>{inline(texto)}</div></li>" if alvo is normais else f"<p>{inline(texto)}</p>")
        saida = f'<ol class="exclusoes">{"".join(normais)}</ol>' if normais else ""
        if fixas:
            saida += ('<div class="caixa nota"><div class="titulo-caixa">Cláusulas gerais</div>'
                      f'{"".join(fixas)}</div>')
        return saida
    return f'<ul class="itens">{"".join(render_item(t, s) for t, s in itens)}</ul>'


def render_paragrafo(linha):
    m = re.match(r"^\*\*Superf[ií]cie:\*\*\s*(.*)$", linha)
    if m:
        partes = [p.strip(" .") for p in re.split(r",\s*|\s+e\s+|\s*\|\s*", m.group(1)) if p.strip(" .")]
        pilulas = "".join(f'<span class="pilula">{html.escape(p)}</span>' for p in partes)
        return f'<div class="superficie">Superfície{pilulas}</div>'
    if re.match(r"^\*\*[^*]+:\*\*", linha):
        return f'<p class="rotulado">{inline(linha)}</p>'
    return f"<p>{inline(linha)}</p>"


def montar_corpo(corpo):
    """Devolve (html_do_miolo, sumário, títulos) a partir do markdown restrito."""
    out, sumario, titulos = [], [], []
    linhas = corpo.splitlines()
    i, secao_aberta, primeira = 0, False, True
    modo_secao, modo_proxima_lista = "", ""
    while i < len(linhas):
        linha = linhas[i]
        if not linha.strip():
            i += 1
            continue
        if linha.startswith("# "):
            num, titulo = dividir_numero(linha[2:].strip())
            if secao_aberta:
                out.append("</section>")
            classe = "secao primeira" if primeira else "secao"
            primeira = False
            ident = ancora_id(num, titulo)
            out.append(f'<section class="{classe}" id="{ident}">')
            num_html = f'<span class="num">{html.escape(num)}</span>' if num else ""
            out.append(f"<h2>{num_html}{html.escape(titulo)}</h2>")
            sumario.append((1, num, titulo))
            titulos.append(titulo)
            secao_aberta = True
            modo_secao = "exclusoes" if "exclus" in titulo.lower() else ""
            modo_proxima_lista = ""
            i += 1
        elif linha.startswith("## "):
            num, titulo = dividir_numero(linha[3:].strip())
            num_html = f'<span class="num">{html.escape(num)}</span>' if num else ""
            out.append(f"<h3>{num_html}{html.escape(titulo)}</h3>")
            sumario.append((2, num, titulo))
            titulos.append(titulo)
            modo_proxima_lista = ""
            i += 1
        elif linha.startswith("### "):
            titulo = linha[4:].strip()
            out.append(f"<h4>{html.escape(titulo)}</h4>")
            titulos.append(titulo)
            modo_proxima_lista = "notas" if titulo.lower().startswith("notas e abrevia") else ""
            i += 1
        elif linha.startswith("- "):
            itens = []
            while i < len(linhas) and (linhas[i].startswith("- ") or re.match(r"^(\t| {2,})- ", linhas[i])):
                if linhas[i].startswith("- "):
                    itens.append((linhas[i][2:].strip(), []))
                elif itens:
                    itens[-1][1].append(linhas[i].strip()[2:].strip())
                i += 1
            out.append(render_lista(itens, modo_proxima_lista or modo_secao))
            modo_proxima_lista = ""
        else:
            texto = linha.strip()
            if modo_secao == "exclusoes" and texto.lower().startswith("este escopo"):
                out.append(f'<p class="intro">{inline(texto)}</p>')
            else:
                out.append(render_paragrafo(texto))
            i += 1
    if secao_aberta:
        out.append("</section>")
    return "\n".join(out), sumario, titulos


def css_string(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def montar_html(meta, corpo_md, paleta, logos):
    miolo, sumario, titulos = montar_corpo(corpo_md)
    fontes = os.path.join(ASSETS, "fonts")
    url = lambda nome: Path(os.path.join(fontes, nome)).as_uri()  # noqa: E731
    font_face = "".join(
        f"@font-face {{ font-family: 'NTec Sans'; font-weight: {peso}; src: url('{url(arq)}'); }}\n"
        for peso, arq in ((400, "FiraSans-Regular.ttf"), (500, "FiraSans-Medium.ttf"),
                          (600, "FiraSans-SemiBold.ttf"), (700, "FiraSans-Bold.ttf"))
    ) + (f"@font-face {{ font-family: 'NTec Mono'; font-weight: 400; src: url('{url('DejaVuSansMono.ttf')}'); }}\n"
         f"@font-face {{ font-family: 'NTec Mono'; font-weight: 600 700; src: url('{url('DejaVuSansMono-Bold.ttf')}'); }}\n")

    variaveis = "\n".join(f"  --{k.replace('_', '-')}: {v};" for k, v in paleta.items())
    rodape = f"[Requisitos] {meta['projeto']} · {meta['cliente']} · NTec Poli Júnior"
    pagina = f"""
@page {{
  size: A4; margin: 18mm 16mm 20mm;
  @bottom-left {{ content: {css_string(rodape)}; font-family: 'NTec Sans', sans-serif; font-size: 7.8pt; color: {paleta['texto2']}; vertical-align: top; padding-top: 5mm; }}
  @bottom-right {{ content: counter(page) " / " counter(pages); font-family: 'NTec Sans', sans-serif; font-size: 7.8pt; color: {paleta['texto2']}; vertical-align: top; padding-top: 5mm; }}
}}
@page :first {{ margin: 0; @bottom-left {{ content: none; }} @bottom-right {{ content: none; }} }}
"""
    estilo = open(os.path.join(ASSETS, "estilo.css"), encoding="utf-8").read()

    if logos.get("cliente"):
        lockup = (f'<img src="{logos["cliente"]}" alt="{html.escape(meta["cliente"])}">'
                  f'<span class="mais">+</span><img src="{logos["poli"]}" alt="Poli Júnior">')
    else:
        lockup = f'<img class="so-poli" src="{logos["poli"]}" alt="Poli Júnior">'

    capa = f"""
<div class="capa">
  <div class="lockup">{lockup}</div>
  <div class="rotulo">Documento de Requisitos</div>
  <h1>{html.escape(meta['projeto'])}</h1>
  <p class="sub">{html.escape(meta['subtitulo'])}</p>
  <div class="rodape"><b>Elaborado por NTec · Poli Júnior</b><br>Para {html.escape(meta['cliente'])} · {html.escape(meta['data'])}</div>
</div>"""

    itens_sumario = "".join(
        f'<li class="nivel{n}"><b>{html.escape(num)}</b>{html.escape(t)}</li>' for n, num, t in sumario
    )
    bloco_sumario = (f'<div class="sumario-bloco"><h2>Sumário</h2><ul class="sumario">{itens_sumario}</ul></div>'
                     if sumario else "")

    doc = f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>[Requisitos] {html.escape(meta['projeto'])}</title>
<style>
{font_face}
:root {{
{variaveis}
}}
{pagina}
{estilo}
</style></head>
<body>
{capa}
<main>
{bloco_sumario}
{miolo}
</main>
</body></html>"""
    return doc, titulos


# ------------------------------------------------------------------ PDF
def localizar_chrome():
    if os.environ.get("CHROME_PATH") and os.path.exists(os.environ["CHROME_PATH"]):
        return os.environ["CHROME_PATH"]
    for nome in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge"):
        achado = shutil.which(nome)
        if achado:
            return achado
    candidatos = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ]
    candidatos += sorted(glob.glob(os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux*/chrome")))
    for c in candidatos:
        if os.path.exists(c):
            return c
    return None


def converter_pdf(html_path, pdf_path):
    chrome = localizar_chrome()
    if chrome is None:
        return False
    perfil = tempfile.mkdtemp(prefix="chrome_req_")
    cmd = [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage",
           "--no-pdf-header-footer", "--allow-file-access-from-files", "--hide-scrollbars",
           f"--user-data-dir={perfil}", "--virtual-time-budget=4000",
           f"--print-to-pdf={pdf_path}", Path(html_path).as_uri()]
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=180)
    except Exception as e:
        sys.exit(f"Erro na conversão para PDF ({chrome}): {e}")
    finally:
        shutil.rmtree(perfil, ignore_errors=True)
    return os.path.exists(pdf_path)


def contar_paginas(pdf):
    try:
        out = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
        return int(re.search(r"Pages:\s+(\d+)", out).group(1))
    except Exception:
        pass
    try:
        from pypdf import PdfReader
        return len(PdfReader(pdf).pages)
    except Exception:
        return None


def conferir_paginas(pdf, total, titulos, pasta_previa):
    """Prévias PNG, páginas com pouco conteúdo e títulos sozinhos no pé da página."""
    avisos = []
    if not shutil.which("pdftoppm") or not total:
        return avisos, None
    os.makedirs(pasta_previa, exist_ok=True)
    for f in glob.glob(os.path.join(pasta_previa, "pagina-*.png")):
        os.remove(f)
    subprocess.run(["pdftoppm", "-r", "60", "-png", pdf, os.path.join(pasta_previa, "pagina")],
                   capture_output=True)
    try:
        from PIL import Image
        arquivos = sorted(glob.glob(os.path.join(pasta_previa, "pagina-*.png")))
        for n, arq in enumerate(arquivos, 1):
            if n == 1:
                continue
            im = Image.open(arq).convert("L")
            w, h = im.size
            # área útil: tira o rodapé (últimos ~9% da página)
            util = im.crop((0, 0, w, int(h * 0.91))).point(lambda v: 255 if v < 235 else 0)
            caixa = util.getbbox()
            ocupado = (caixa[3] / (h * 0.91)) if caixa else 0
            if ocupado < 0.35 and n < len(arquivos):
                avisos.append(f"página {n}: só {ocupado:.0%} ocupada (confira se é fim de seção curta ou sobra evitável)")
    except Exception:
        pass
    if shutil.which("pdftotext"):
        norm = lambda s: re.sub(r"\s+", " ", re.sub(r"^\d+(\.\d+)*\.?\s*", "", s)).strip().lower()  # noqa: E731
        alvos = {norm(t) for t in titulos}
        for n in range(2, total + 1):
            txt = subprocess.run(["pdftotext", "-f", str(n), "-l", str(n), "-layout", pdf, "-"],
                                 capture_output=True, text=True).stdout
            linhas = [l.strip() for l in txt.splitlines() if l.strip()]
            linhas = [l for l in linhas if "[Requisitos]" not in l and not re.fullmatch(r"\d+ / \d+", l)]
            if linhas and n < total and norm(linhas[-1]) in alvos:
                avisos.append(f"página {n}: título \"{linhas[-1]}\" sozinho no pé da página")
    return avisos, pasta_previa


def saida_padrao(markdown):
    if os.path.isdir("/mnt/user-data/outputs"):
        return "/mnt/user-data/outputs"
    return os.path.dirname(os.path.abspath(markdown))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("markdown")
    ap.add_argument("--saida", default=None,
                    help="pasta do PDF (padrão: /mnt/user-data/outputs se existir; senão, a do markdown)")
    ap.add_argument("--forcar", action="store_true", help="gera mesmo com marcadores internos no texto")
    args = ap.parse_args()

    meta, corpo, linhas_cabecalho = ler_markdown(args.markdown)
    inicio = linhas_cabecalho + 1
    pasta_md = os.path.dirname(os.path.abspath(args.markdown))
    saida = args.saida or saida_padrao(args.markdown)

    erros = checar_dialeto(corpo, inicio)
    if erros:
        print("Sintaxe fora do dialeto. Sairia literal no PDF:")
        print("\n".join(erros))
        print("Reescreva essas linhas no formato de references/formato-markdown.md e rode de novo.")
        sys.exit(3)

    achados = checar_marcadores(corpo, inicio)
    if achados and not args.forcar:
        print("Marcadores internos encontrados. Documento de contrato não pode levá-los:")
        print("\n".join(achados))
        print("Resolva no texto (ou pergunte ao usuário) e rode de novo.")
        sys.exit(2)

    hoje = datetime.date.today()
    meta.setdefault("data", f"{MESES[hoje.month - 1]} de {hoje.year}")

    if "logo_cliente" not in meta:
        print("Front matter sem 'logo_cliente'. Ponha o arquivo da logo do cliente ou 'nenhuma', "
              "depois de confirmar com o CN que não há logo.")
        sys.exit(5)
    logo_cliente = meta["logo_cliente"]
    if logo_cliente.lower() in ("", "nenhuma", "não", "nao", "sem"):
        logo_cliente = None
    elif not os.path.isabs(logo_cliente):
        logo_cliente = os.path.join(pasta_md, logo_cliente)
    if logo_cliente and not os.path.exists(logo_cliente):
        print(f"Logo do cliente não encontrada: {logo_cliente}")
        sys.exit(5)

    paleta, avisos_paleta = pal.montar_paleta(logo_cliente, ler_cores(meta.get("cores")))
    logos = {"poli": pal.logo_branca_data_uri(pal.LOGO_POLI)[0]}
    if logo_cliente:
        logos["cliente"] = pal.logo_branca_data_uri(logo_cliente)[0]

    documento, titulos = montar_html(meta, corpo, paleta, logos)
    nome = f"[Requisitos] {meta['projeto']}".replace("/", "-")
    html_path = os.path.join(pasta_md, nome + ".html")
    open(html_path, "w", encoding="utf-8").write(documento)

    os.makedirs(saida, exist_ok=True)
    destino = os.path.join(saida, nome + ".pdf")
    if not converter_pdf(html_path, destino):
        print("Chrome (ou Chromium/Edge) não encontrado, então o PDF não foi gerado.")
        print(f"O HTML está em: {html_path}")
        print("Abra no Chrome, Imprimir → Salvar como PDF, com 'Gráficos de plano de fundo' ligado e margens 'Padrão'.")
        sys.exit(4)

    total = contar_paginas(destino)
    avisos_paginas, previa = conferir_paginas(destino, total, titulos, os.path.join(pasta_md, "previa"))

    print(f"PDF: {destino}")
    print(f"HTML: {html_path}")
    if previa:
        print(f"Prévias: {previa}/pagina-*.png")
    print(f"Páginas: {total} (inclui a capa)")
    print("Capa: " + ("logo do cliente + logo da Poli Júnior" if logo_cliente else "só a logo da Poli Júnior (sem logo_cliente)"))
    print("Paleta: " + " · ".join(f"{k} {paleta[k]}" for k in ("ancora", "destaque", "apoio", "acento")))
    for a in avisos_paleta:
        print("Aviso de paleta:", a)
    for a in avisos_paginas:
        print("Aviso de página:", a)
    if total and total - 1 > LIMITE_PAGINAS:
        print(f"ATENÇÃO: passou de {LIMITE_PAGINAS} páginas de miolo. Corte densidade (RNs fracas e detalhe de SID), "
              "nunca funcionalidade discutida.")


if __name__ == "__main__":
    main()
