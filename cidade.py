"""Desenha a cidade de contribuições e o mapa de metrô, em versão dia e noite.

Uso: GH_TOKEN=... python cidade.py      (só biblioteca padrão; precisa do `gh`)
"""
import base64
import json
import random
import subprocess
from datetime import date
from pathlib import Path

LOGIN = "Ruan-Carlos-Correa"
AQUI = Path(__file__).parent
FONTE = base64.b64encode((AQUI / "fonte.woff").read_bytes()).decode()
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()
SEMANAS = 26

TEMAS = {
    "dia": dict(
        ceu=("#8ccbe6", "#e4f3ee"), texto="#12324a", chao="#b9d3a4", lateral="#8aa679", rua="#66757f",
        faixa="#dfe6e8", arvore="#4c8f5a", tronco="#6d5240", guindaste="#e0a100",
        # (topo, frente, lado) por nível de contribuições
        predios=[("#fbf6e9", "#e9dfc6", "#cbbf9f"), ("#a9d3dc", "#78b2c0", "#558e9d"),
                 ("#3d8ba3", "#27708a", "#1a566c"), ("#f0795a", "#dc5a3a", "#b04227")],
        janela="#ffffff", brilho=.62),
    "noite": dict(
        ceu=("#0a1130", "#4b3f78"), texto="#f4eeda", chao="#24345a", lateral="#17223f", rua="#111a33",
        faixa="#5b6a96", arvore="#1f5a55", tronco="#1a2440", guindaste="#ffc24b",
        predios=[("#4a5a8c", "#33416e", "#263157"), ("#5468a8", "#3b4d88", "#2b3a6a"),
                 ("#6175bd", "#435799", "#304178"), ("#c65f66", "#9a4254", "#732f43")],
        janela="#ffd071", brilho=.95),
}


def px(w, d, z=0):
    """Semana w, dia da semana d e altura z viram ponto na tela."""
    return 140 + 27 * w - 15 * d, 446 - 7.5 * w + 11 * d - z


def poli(cor, *pts, extra=""):
    return f'<path fill="{cor}" {extra}d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}Z"/>'


def caixa(w0, w1, d0, d1, h, cores):
    topo, frente, lado = cores
    return (poli(lado, px(w1, d0), px(w1, d1), px(w1, d1, h), px(w1, d0, h))
            + poli(frente, px(w0, d1), px(w1, d1), px(w1, d1, h), px(w0, d1, h))
            + poli(topo, px(w0, d0, h), px(w1, d0, h), px(w1, d1, h), px(w0, d1, h)))


def janelas(w, d, h, sorte, noite):
    """Todas as janelas acesas do prédio em um path só, para o arquivo ficar leve."""
    p = ""
    for z in range(6, int(h) - 5, 8):
        for c in range(3):
            if sorte.random() < (.6 if noite else .85):
                x, y = px(w + .2 + c * .23, d + .86, z)
                p += f"M{x:.1f} {y:.1f}v-4l3.6-1v4z"
    return p


def cabecalho(larg, alt, titulo, css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {larg} {alt}" role="img"><title>{titulo}</title>'
            f"<style>@font-face{{font-family:P;font-weight:500 900;src:url(data:font/woff;base64,{FONTE})}}"
            f"text{{font-family:P,'Arial Narrow',sans-serif}}{css}"
            "@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>")


def cidade(dias, total, nome):
    t, noite = TEMAS[nome], nome == "noite"
    dias = dias[-SEMANAS:]
    cheios = [(n, dt) for sem in dias for _, dt, n in sem if n]
    maior, recorde = max(cheios, default=(1, date.today()))
    hoje = dias[-1][-1][1]
    fim = px(SEMANAS + .6, 7.6)
    ini = px(-.6, 7.6)
    css = (
        ".p{animation:s .9s cubic-bezier(.2,.9,.3,1) both}@keyframes s{from{transform:scaleY(0)}}"
        ".c{animation:c 14s linear infinite}"
        f"@keyframes c{{0%{{opacity:0;transform:none}}4%,96%{{opacity:1}}to{{opacity:0;transform:translate({fim[0]-ini[0]:.0f}px,{fim[1]-ini[1]:.0f}px)}}}}"
        ".n{animation:n 70s linear infinite alternate}@keyframes n{to{transform:translateX(160px)}}"
        ".e{animation:e 4s ease-in-out infinite alternate}@keyframes e{to{opacity:.15}}"
        ".g{animation:g 9s ease-in-out infinite alternate}@keyframes g{to{transform:translateX(-13px)}}")
    s = [cabecalho(900, 580, f"Cidade em que cada prédio é um dia de contribuições de {LOGIN}", css)]
    s.append(f'<defs><linearGradient id="a" x2="0" y2="1"><stop stop-color="{t["ceu"][0]}"/><stop offset="1" stop-color="{t["ceu"][1]}"/></linearGradient>'
             '<clipPath id="r"><rect width="900" height="580" rx="16"/></clipPath></defs><g clip-path="url(#r)"><path fill="url(#a)" d="M0 0h900v580H0z"/>')
    sorte = random.Random(7)
    if noite:
        for i in range(70):
            s.append(f'<circle cx="{sorte.randrange(900)}" cy="{sorte.randrange(330)}" r="{sorte.choice((.8, 1.1, 1.6))}" fill="#fff" opacity=".75"'
                     + (f' class="e" style="animation-delay:-{i % 8}s"' if i % 3 == 0 else "") + "/>")
        s.append('<path fill="#f7ecc8" d="M812 48a34 34 0 1 0 26 56 40 40 0 0 1-26-56z"/>')
    else:
        s.append('<circle cx="818" cy="78" r="34" fill="#fff3c4"/>')
        for x, y, k in ((430, 70, 1), (610, 128, .7), (30, 330, .8)):
            s.append(f'<g class="n"><path transform="translate({x} {y}) scale({k})" fill="#fff" opacity=".85" d="M18 34a17 17 0 0 1 3-34 26 26 0 0 1 47-3 20 20 0 0 1 31 17 11 11 0 0 1-2 20z"/></g>')

    # terreno e avenida
    a, b, W = -.5, 8.3, SEMANAS + .5
    s.append(poli(t["lateral"], px(a, b), px(W, b), px(W, b, -16), px(a, b, -16)))
    s.append(poli(t["lateral"], px(W, -.4), px(W, b), px(W, b, -16), px(W, -.4, -16)))
    s.append(poli(t["chao"], px(a, -.4), px(W, -.4), px(W, b), px(a, b)))
    s.append(poli(t["rua"], px(a, 7.15), px(W, 7.15), px(W, 8.05), px(a, 8.05)))
    (x0, y0), (x1, y1) = px(a, 7.6), px(W, 7.6)
    s.append(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="{t["faixa"]}" stroke-dasharray="9 9" stroke-width="1.3"/>')

    # quem é desenhado depois cobre: da semana mais antiga para a mais nova, de domingo a sábado
    folga = SEMANAS - len(dias)
    for i in range(len(dias)):
        w = i + folga
        for d, dt, n in dias[i]:
            sorte = random.Random(dt.toordinal())
            if not n and dt != hoje:
                if sorte.random() < .5:
                    x, y = px(w + .5, d + .5)
                    s.append(f'<path fill="{t["tronco"]}" d="M{x-1:.1f} {y:.1f}v-6h2v6z"/><circle cx="{x:.1f}" cy="{y-9:.1f}" r="5.5" fill="{t["arvore"]}"/>')
                continue
            h = 7 + 185 * n / maior
            nivel = min(3, int(4 * n / maior))
            x, y = px(w + .1, d + .86)
            corpo = caixa(w + .1, w + .9, d + .12, d + .86, h, t["predios"][nivel])
            jan = janelas(w, d, h, sorte, noite)
            if jan:
                corpo += f'<path fill="{t["janela"]}" opacity="{t["brilho"]}" d="{jan}"/>'
            s.append(f'<g class="p" style="transform-origin:{x:.0f}px {y:.0f}px;animation-delay:{w*45+d*20}ms">{corpo}</g>')
            if dt == hoje:  # o prédio de hoje ainda está em obra
                gx, gy = px(w + .5, d + .5, h)
                s.append(f'<g fill="none" stroke="{t["guindaste"]}" stroke-width="2.4" stroke-linecap="round"><path d="M{gx:.1f} {gy:.1f}v-74M{gx+18:.1f} {gy-62:.1f}h-62M{gx:.1f} {gy-74:.1f}l-40 12M{gx:.1f} {gy-74:.1f}l16 12"/>'
                         f'<path class="g" stroke-width="1.6" d="M{gx-22:.1f} {gy-62:.1f}v26m-5 0h10v7h-10z"/></g><path fill="{t["guindaste"]}" d="M{gx+12:.1f} {gy-62:.1f}h9v9h-9z"/>')

    for k, cor in enumerate(("#e4572e", "#f2b632", "#ffffff", "#3f8efc")):
        x, y = px(-.6, 7.42)
        farol = '<path fill="#ffe9a8" opacity=".5" d="M14-6l28-13v11z"/>' if noite else ""
        s.append(f'<g class="c" style="transform:translate({(k+.5)*(fim[0]-ini[0])/4:.0f}px,{(k+.5)*(fim[1]-ini[1])/4:.0f}px);animation-delay:-{k*3.6+1:.1f}s"><g transform="translate({x:.1f} {y+3:.1f})">{farol}<path fill="{cor}" d="M0 0l14-4v-4.500l-3 .5-2.500-2.800-6 1.600-1.200 3.200-1.300.4z"/></g></g>')

    c = t["texto"]
    numero = f"{total:,}".replace(",", ".")
    s.append(f'<g fill="{c}"><g font-weight="900" font-size="128"><text x="34" y="128">RUAN</text><text x="34" y="236">CARLOS</text></g>'
             f'<text x="37" y="276" font-size="26" font-weight="600">Desenvolvedor na Patrimonium Contabilidade</text>'
             f'<g text-anchor="end"><text x="866" y="502" font-size="46" font-weight="850">{numero} contribuições</text>'
             f'<text x="866" y="536" font-size="25" font-weight="600">Prédio mais alto: {maior}, em {recorde.day} de {MESES[recorde.month-1]}</text></g></g></g></svg>')
    return "".join(s)


LINHAS = [
    ("Interface", "#e4572e", ["TypeScript", "React", "Next.js", "Tailwind"]),
    ("Servidor", "#2f86c9", ["Python", "Flask", "Celery", "PostgreSQL"]),
    ("Infra", "#2c9a69", ["Linux", "Docker", "Nginx", "GitHub Actions"]),
    ("IA e dados", "#d79a10", ["Claude", "MCP", "BigQuery"]),
]


def metro(nome):
    t = TEMAS[nome]
    fundo, c = ("#f3f7f6", t["texto"]) if nome == "dia" else ("#101937", t["texto"])
    css = "@keyframes t{0%{offset-distance:0%;opacity:0}5%,88%{opacity:1}97%,to{offset-distance:100%;opacity:0}}"
    s = [cabecalho(900, 440, "Mapa de metrô das tecnologias que uso", css), f'<rect width="900" height="440" rx="16" fill="{fundo}"/>']
    frente = []
    for i, (linha, cor, ests) in enumerate(LINHAS):
        y, fim = 76 + i * 100, 196 + i * 17
        dobra = 722 - abs(fim - y) - (10 * min(i, 3 - i))
        rota = f"M40 {y}H{dobra}L{dobra+abs(fim-y)} {fim}H756"
        s.append(f'<path d="{rota}" fill="none" stroke="{cor}" stroke-width="11" stroke-linejoin="round" stroke-linecap="round"/>')
        frente.append(f'<g style="offset-path:path(\'{rota}\');offset-distance:{18+i*17}%;animation:t {11+i*1.7}s ease-in-out -{i*3+2}s infinite"><rect x="-19" y="-8" width="38" height="16" rx="6" fill="{c}"/><path stroke="{fundo}" stroke-width="5" stroke-dasharray="6 4" d="M-13 0h27"/></g>')
        frente.append(f'<text x="34" y="{y+36}" font-size="21" font-weight="800" fill="{c}">Linha {linha}</text>')
        for k, e in enumerate(ests):
            x = 78 + k * 150
            s.append(f'<circle cx="{x}" cy="{y}" r="10" fill="{fundo}" stroke="{c}" stroke-width="4"/>')
            frente.append(f'<text x="{x-10}" y="{y-20}" font-size="25" font-weight="650" fill="{c}">{e}</text>')
    s += frente
    s.append(f'<rect x="742" y="178" width="28" height="87" rx="14" fill="{fundo}" stroke="{c}" stroke-width="5"/>'
             f'<text x="784" y="231" font-size="28" font-weight="850" fill="{c}">Produção</text></svg>')
    return "".join(s)


def buscar():
    q = ("query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{totalContributions "
         "weeks{contributionDays{weekday date contributionCount}}}}}}")
    r = subprocess.run(["gh", "api", "graphql", "-f", f"query={q}", "-f", f"l={LOGIN}"], check=True, capture_output=True, text=True, encoding="utf-8")
    cal = json.loads(r.stdout)["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    dias = [[(d["weekday"], date.fromisoformat(d["date"]), d["contributionCount"]) for d in s["contributionDays"]] for s in cal["weeks"]]
    return dias, cal["totalContributions"]


if __name__ == "__main__":
    dias, total = buscar()
    assert total and len(dias) >= SEMANAS, f"calendário estranho: {total} contribuições em {len(dias)} semanas"
    for nome in TEMAS:
        (AQUI / f"img/cidade-{nome}.svg").write_text(cidade(dias, total, nome), encoding="utf-8", newline="\n")
        (AQUI / f"img/metro-{nome}.svg").write_text(metro(nome), encoding="utf-8", newline="\n")
    print(f"{total} contribuições desenhadas")
