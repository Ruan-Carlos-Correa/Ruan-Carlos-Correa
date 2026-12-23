"""Desenha a cidade: cada prédio é um dia de contribuições, e o metrô embaixo é a stack.

O mesmo desenho traz a cena de dia e a de noite; um ciclo de 40 s passa de uma para a outra.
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
SEMANAS = 26
CICLO = 40
FUNDO = 322  # profundidade da ilha

TEMAS = {
    "dia": dict(
        ceu=("#5fb4dd", "#e9f5ee"), chao="#b9d3a4", rua="#66757f", faixa="#dfe6e8",
        arvore="#4c8f5a", tronco="#6d5240", guindaste="#e0a100", nuvem=("#ffffff", .9),
        terra=("#94694a", "#815a42", "#6d4b3a", "#5a3d32"), lado=("#79543b", "#694835", "#583c2e", "#483028"),
        pedra="#ffffff", tunel="#2b1d1a", poco="#3a2822",
        # (topo, frente, lado) por nível de contribuições
        predios=[("#fbf6e9", "#e9dfc6", "#cbbf9f"), ("#a9d3dc", "#78b2c0", "#558e9d"),
                 ("#3d8ba3", "#27708a", "#1a566c"), ("#f0795a", "#dc5a3a", "#b04227")],
        janela="#ffffff", brilho=.62),
    "noite": dict(
        ceu=("#080d28", "#4b3f78"), chao="#24345a", rua="#111a33", faixa="#5b6a96",
        arvore="#1f5a55", tronco="#1a2440", guindaste="#ffc24b", nuvem=("#8d84bd", .28),
        terra=("#35305f", "#2c2853", "#242147", "#1c1a3a"), lado=("#282449", "#211e40", "#1b1836", "#15132c"),
        pedra="#ffffff", tunel="#0b0a1c", poco="#100e26",
        predios=[("#4a5a8c", "#33416e", "#263157"), ("#5468a8", "#3b4d88", "#2b3a6a"),
                 ("#6175bd", "#435799", "#304178"), ("#c65f66", "#9a4254", "#732f43")],
        janela="#ffd071", brilho=.95),
}

LINHAS = [
    ("#ff6b45", ["TypeScript", "React", "Next.js", "Tailwind"]),
    ("#3fa9f5", ["Python", "Flask", "Celery", "PostgreSQL"]),
    ("#3ccb87", ["Linux", "Docker", "Nginx", "GitHub Actions"]),
    ("#ffc233", ["Claude", "MCP", "BigQuery"]),
]

# Ciclo: 0-40% noite, 40-47% amanhece, 47-80% dia, 80-98% pôr do sol e anoitecer
CSS = f"""
.p{{animation:p .9s cubic-bezier(.2,.9,.3,1) both}}@keyframes p{{from{{transform:scaleY(0)}}}}
.z{{animation:z {CICLO}s linear var(--d) infinite}}@keyframes z{{0%,40%{{opacity:1}}47%,91%{{opacity:0}}98%,to{{opacity:1}}}}
.sol{{animation:sol {CICLO}s ease-in-out var(--d) infinite}}@keyframes sol{{0%,38%{{transform:translate(70px,460px)}}54%,80%{{transform:none}}97%,to{{transform:translate(70px,460px)}}}}
.lua{{animation:lua {CICLO}s ease-in-out var(--d) infinite}}@keyframes lua{{0%,30%{{transform:none}}46%,88%{{transform:translate(70px,460px)}}to{{transform:none}}}}
.o{{opacity:0;animation:o {CICLO}s linear var(--d) infinite}}@keyframes o{{0%,38%{{opacity:.6}}44%{{opacity:.95}}54%,80%{{opacity:0}}92%{{opacity:1}}to{{opacity:.6}}}}
.n{{animation:n 60s linear infinite alternate}}@keyframes n{{to{{transform:translateX(150px)}}}}
.e{{animation:e 3s ease-in-out infinite alternate}}@keyframes e{{to{{opacity:.1}}}}
.g{{animation:g 8s ease-in-out infinite alternate}}@keyframes g{{to{{transform:translateX(-14px)}}}}
.b{{animation:b 7s ease-in-out infinite alternate}}@keyframes b{{to{{transform:translateY(-22px)}}}}
.a{{animation:a 1.6s steps(1) infinite}}@keyframes a{{50%{{opacity:.15}}}}
.v{{animation:v 26s linear infinite}}@keyframes v{{0%{{transform:translate(-620px,70px)}}60%,to{{transform:translate(520px,-60px)}}}}
.f{{opacity:0;transform-box:fill-box;transform-origin:center;animation:f 5s ease-out infinite}}@keyframes f{{0%{{opacity:0;transform:scale(.05)}}6%{{opacity:1}}26%{{opacity:.9;transform:none}}40%,to{{opacity:0;transform:translateY(9px)}}}}
.x{{opacity:0;animation:x 9s ease-in infinite}}@keyframes x{{0%{{opacity:0;transform:none}}2%{{opacity:1}}9%,to{{opacity:0;transform:translate(-210px,95px)}}}}
.u{{animation:u 7s ease-in-out infinite alternate}}@keyframes u{{0%,12%{{transform:none}}88%,to{{transform:translateY(-232px)}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"""


def px(w, d, z=0):
    """Semana w, dia da semana d e altura z viram ponto na tela."""
    return 140 + 27 * w - 15 * d, 446 - 7.5 * w + 11 * d - z


INCL = 7.5 / 27
ESQ, DIR, FRENTE = -.5, SEMANAS + .5, 8.3
LARG = 27 * (DIR - ESQ)


def poli(cor, *pts):
    return f'<path fill="{cor}" d="M{"L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}Z"/>'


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


def fundo(t, nome):
    sorte, s = random.Random(7), []
    s.append(f'<defs><linearGradient id="c{nome}" x2="0" y2="1"><stop stop-color="{t["ceu"][0]}"/><stop offset="1" stop-color="{t["ceu"][1]}"/></linearGradient></defs>'
             f'<path fill="url(#c{nome})" d="M0 0h900v880H0z"/>')
    if nome == "noite":
        for i in range(120):
            pisca = f' class="e" style="animation-delay:-{i % 7}s"' if i % 3 == 0 else ""
            s.append(f'<circle cx="{sorte.randrange(900)}" cy="{sorte.randrange(860)}" r="{sorte.choice((.8, 1.1, 1.7))}" fill="#fff" opacity=".75"{pisca}/>')
        s.append('<g class="lua"><path fill="#f7ecc8" transform="translate(165 120) scale(1.7) translate(-812 -78)" d="M812 42a34 34 0 1 0 26 56 40 40 0 0 1-26-56z"/></g>')
        s.append('<path class="x" stroke="#fff" stroke-width="2" stroke-linecap="round" d="M560 40l46-21"/>')
        for i, (x, y, r, cor) in enumerate(((370, 120, 66, "#ffc24b"), (520, 80, 46, "#ff6b7d"), (285, 250, 40, "#6fe0ff"), (800, 120, 50, "#b3f28b"), (445, 215, 34, "#e39bff"))):
            raios = "".join(f'<path transform="rotate({a} {x} {y})" d="M{x} {y-r*.35:.0f}v-{r*.65:.0f}"/>' for a in range(0, 360, 24))
            s.append(f'<g class="f" style="animation-delay:{2 + i * 1.1:.1f}s" stroke="{cor}" stroke-width="2.6" stroke-linecap="round" stroke-dasharray="7 5">{raios}</g>')
    else:
        s.append('<defs><linearGradient id="por" x2="0" y2="1"><stop stop-color="#4a3f86"/><stop offset=".38" stop-color="#e8667a"/><stop offset=".62" stop-color="#ffb35c"/><stop offset="1" stop-color="#ffe3a3"/></linearGradient></defs>'
                 '<path class="o" fill="url(#por)" d="M0 0h900v880H0z"/>'
                 '<g class="sol"><circle cx="165" cy="125" r="98" fill="#fff6cf" opacity=".22"/><circle cx="165" cy="125" r="76" fill="#fff6cf" opacity=".4"/><circle cx="165" cy="125" r="54" fill="#fff1b8"/></g>')
    cor, op = t["nuvem"]
    for x, y, k in ((300, 90, 1.2), (560, 60, .7), (40, 300, .9), (540, 760, 1.2), (740, 560, .8), (250, 830, .8)):
        s.append(f'<g class="n" style="animation-duration:{40 + 25 * k:.0f}s"><path transform="translate({x} {y}) scale({k})" fill="{cor}" opacity="{op}" d="M18 34a17 17 0 0 1 3-34 26 26 0 0 1 47-3 20 20 0 0 1 31 17 11 11 0 0 1-2 20z"/></g>')
    pano, faixa, brasa = ("#c4526a", "#e9a66b", .9) if nome == "noite" else ("#ef6f51", "#fff3dc", 0)
    for x, y, k, dur in ((765, 745, 1.25, 7), (72, 400, .5, 5)):
        s.append(f'<g class="b" style="animation-duration:{dur}s"><g transform="translate({x} {y}) scale({k})"><path stroke="#5b4636" stroke-width="1.5" d="M-14-6L-7 20M14-6L7 20"/>'
                 f'<path fill="{pano}" d="M-9 0C-34-14-48-34-48-56a48 48 0 0 1 96 0C48-34 34-14 9 0z"/><path fill="{faixa}" d="M-5 0C-20-18-24-38-24-56-24-82-14-100 0-104 14-100 24-82 24-56 24-38 20-18 5 0z"/>'
                 f'<path fill="{pano}" d="M-2 0C-8-20-9-40-9-56-9-82-5-98 0-104 5-98 9-82 9-56 9-40 8-20 2 0z"/><circle cy="4" r="6" fill="#ffd071" opacity="{brasa}"/><path fill="#8a6242" d="M-9 20H9l-2 14H-7z"/></g></g>')
    luz = '<circle class="a" cx="3" cy="7" r="2.6" fill="#ff4d4d"/>' if nome == "noite" else '<path stroke="#fff" stroke-width="2.4" stroke-linecap="round" opacity=".55" d="M-120 13L-8 1"/>'
    s.append(f'<g class="v"><g transform="translate(560 110)">{luz}<path fill="{"#8f8ac4" if nome == "noite" else "#fff"}" d="M-6-6l5 5 14-2-7-12 5-.5 13 11 13-1.500c6 0 6 5 0 6l-13 2-9 14-5 .5 3-13-14 1.500-5 4-3 .3 2-8z"/></g></g>')
    return "".join(s)


def subsolo(t):
    """Corte da ilha: camadas de terra e, na face da frente, as quatro linhas de metrô."""
    s, alt = [], FUNDO / 4
    for i in range(4):
        z0, z1 = -i * alt, -(i + 1) * alt
        s.append(poli(t["lado"][i], px(DIR, -.4, z0), px(DIR, FRENTE, z0), px(DIR, FRENTE, z1), px(DIR, -.4, z1)))
        s.append(poli(t["terra"][i], px(ESQ, FRENTE, z0), px(DIR, FRENTE, z0), px(DIR, FRENTE, z1), px(ESQ, FRENTE, z1)))
    ox, oy = px(ESQ, FRENTE)
    s.append(f'<g transform="matrix(1 {-INCL:.4f} 0 1 {ox:.1f} {oy:.1f})">')
    sorte = random.Random(3)
    for _ in range(60):
        x, y, r = sorte.randrange(12, 700), sorte.randrange(10, FUNDO - 10), sorte.choice((2, 3, 4.5))
        s.append(f'<ellipse cx="{x}" cy="{y}" rx="{r*1.5}" ry="{r}" fill="{t["pedra"]}" opacity=".07"/>')
    poco = LARG - 44
    s.append(f'<rect x="{poco-15:.0f}" y="0" width="30" height="{FUNDO-26}" fill="{t["poco"]}"/><path stroke="#fff" opacity=".25" stroke-dasharray="3 5" d="M{poco:.0f} 0v{FUNDO-30}"/>')
    trens = []
    for i, (cor, ests) in enumerate(LINHAS):
        y = 57 + i * 76
        s.append(f'<rect x="14" y="{y-13}" width="{poco-6:.0f}" height="26" rx="13" fill="{t["tunel"]}"/>'
                 f'<path d="M28 {y}H{poco:.0f}" stroke="{cor}" stroke-width="5" stroke-linecap="round"/>')
        rota = f"M48 {y}H{poco-24:.0f}"
        volta = " alternate" if i % 2 else " alternate-reverse"
        trens.append(f'<g style="offset-path:path(\'{rota}\');offset-distance:{20+i*19}%;animation:t {9+i*1.6:.1f}s ease-in-out -{i*2+1}s infinite{volta}">'
                     f'<rect x="-31" y="-8" width="62" height="16" rx="6" fill="{cor}"/><path stroke="#fff8dc" stroke-width="6" stroke-dasharray="8 4" d="M-24-1h49"/></g>')
        for k, e in enumerate(ests):
            x = 58 + k * 150
            s.append(f'<circle cx="{x}" cy="{y}" r="8.500" fill="#fff" stroke="{cor}" stroke-width="4.500"/>'
                     f'<text x="{x-10}" y="{y-20}" font-size="25" font-weight="700" fill="#fff">{e}</text>')
    s += trens
    s.append(f'<g class="u"><rect x="{poco-11:.0f}" y="{FUNDO-56}" width="22" height="26" rx="4" fill="#fff8dc"/><path stroke="{t["poco"]}" stroke-width="2" d="M{poco:.0f} {FUNDO-54}v22"/></g>')
    s.append("</g>")
    return "".join(s)


def cena(dias, nome):
    t, noite = TEMAS[nome], nome == "noite"
    maior = max(n for sem in dias for _, _, n in sem) or 1
    hoje = dias[-1][-1][1]
    s = [fundo(t, nome), subsolo(t)]
    s.append(poli(t["chao"], px(ESQ, -.4), px(DIR, -.4), px(DIR, FRENTE), px(ESQ, FRENTE)))
    s.append(poli(t["rua"], px(ESQ, 7.15), px(DIR, 7.15), px(DIR, 8.05), px(ESQ, 8.05)))
    (x0, y0), (x1, y1) = px(ESQ, 7.6), px(DIR, 7.6)
    s.append(f'<path d="M{x0:.1f} {y0:.1f}L{x1:.1f} {y1:.1f}" stroke="{t["faixa"]}" stroke-dasharray="9 9" stroke-width="1.3"/>')

    # quem é desenhado depois cobre: da semana mais antiga para a mais nova, de domingo a sábado
    for w, semana in enumerate(dias, SEMANAS - len(dias)):
        for d, dt, n in semana:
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
            if nivel == 3:
                ax, ay = px(w + .5, d + .5, h)
                corpo += (f'<path stroke="{t["predios"][3][2]}" stroke-width="1.600" d="M{ax:.1f} {ay:.1f}v-17"/>'
                          f'<circle class="a" style="animation-delay:-{n % 8 / 5}s" cx="{ax:.1f}" cy="{ay-18:.1f}" r="2.400" fill="#ff4d4d"/>')
            s.append(f'<g class="p" style="transform-origin:{x:.0f}px {y:.0f}px;animation-delay:{w*45+d*20}ms">{corpo}</g>')
            if dt == hoje:  # o prédio de hoje ainda está em obra
                gx, gy = px(w + .5, d + .5, h)
                s.append(f'<g fill="none" stroke="{t["guindaste"]}" stroke-width="2.4" stroke-linecap="round"><path d="M{gx:.1f} {gy:.1f}v-74M{gx+18:.1f} {gy-62:.1f}h-62M{gx:.1f} {gy-74:.1f}l-40 12M{gx:.1f} {gy-74:.1f}l16 12"/>'
                         f'<path class="g" stroke-width="1.6" d="M{gx-22:.1f} {gy-62:.1f}v26m-5 0h10v7h-10z"/></g><path fill="{t["guindaste"]}" d="M{gx+12:.1f} {gy-62:.1f}h9v9h-9z"/>')

    vx, vy = LARG + 30, -(LARG + 30) * INCL
    for k, cor in enumerate(("#e4572e", "#f2b632", "#ffffff", "#3f8efc")):
        x, y = px(-.6, 7.42)
        farol = '<path fill="#ffe9a8" opacity=".5" d="M14-6l28-13v11z"/>' if noite else ""
        s.append(f'<g class="c" style="transform:translate({(k+.5)*vx/4:.0f}px,{(k+.5)*vy/4:.0f}px);animation-delay:-{k*3.6+1:.1f}s"><g transform="translate({x:.1f} {y+3:.1f})">{farol}'
                 f'<path fill="{cor}" d="M0 0l14-4v-4.500l-3 .5-2.500-2.800-6 1.600-1.200 3.200-1.300.4z"/></g></g>')
    return "".join(s)


def desenho(dias, comeca):
    """`comeca` é o tema do visitante: define a hora em que a animação começa e a versão parada."""
    dias = dias[-SEMANAS:]
    atraso = 0 if comeca == "noite" else -CICLO * .52
    vx, vy = LARG + 30, -(LARG + 30) * INCL
    css = CSS + (f".c{{animation:c 14s linear infinite}}@keyframes c{{0%{{opacity:0;transform:none}}4%,96%{{opacity:1}}to{{opacity:0;transform:translate({vx:.0f}px,{vy:.0f}px)}}}}"
                 "@keyframes t{0%,6%{offset-distance:0%}94%,to{offset-distance:100%}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 880" role="img" style="--d:{atraso}s"><title>Cidade de contribuições</title>'
            f"<style>@font-face{{font-family:P;font-weight:500 900;src:url(data:font/woff;base64,{FONTE})}}text{{font-family:P,'Arial Narrow',sans-serif}}{css}</style>"
            '<clipPath id="r"><rect width="900" height="880" rx="16"/></clipPath><g clip-path="url(#r)">'
            f'{cena(dias, "dia")}<g class="z" opacity="{1 if comeca == "noite" else 0}">{cena(dias, "noite")}</g></g></svg>')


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
        (AQUI / f"img/cidade-{nome}.svg").write_text(desenho(dias, nome), encoding="utf-8", newline="\n")
    print(f"{total} contribuições desenhadas")
