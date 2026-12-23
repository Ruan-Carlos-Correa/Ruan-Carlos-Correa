"""Ligue 4 nas janelas do prédio: visitantes contra o bot, jogado por issues.

python jogo.py              joga as issues abertas e reescreve o README
python jogo.py --responder  comenta e fecha as issues já jogadas (rodar depois de publicar)
python jogo.py --teste      confere as regras
"""
import json
import random
import re
import subprocess
import sys
from pathlib import Path

REPO = "Ruan-Carlos-Correa/Ruan-Carlos-Correa"
AQUI = Path(__file__).parent
ESTADO, README = AQUI / "jogo.json", AQUI / "README.md"
COLS, LINS = 7, 6
PROFUNDIDADE = 4  # quantas jogadas o bot olha à frente; aumente para um bot mais difícil
ORDEM = (3, 2, 4, 1, 5, 0, 6)

QUATROS = [[(c + i * dc, l + i * dl) for i in range(4)]
           for c in range(COLS) for l in range(LINS) for dc, dl in ((1, 0), (0, 1), (1, 1), (1, -1))
           if c + 3 * dc < COLS and 0 <= l + 3 * dl < LINS]


def peca(t, c, l):
    return t[c][l] if l < len(t[c]) else ""


def linha_vencedora(t):
    for q in QUATROS:
        a = peca(t, *q[0])
        if a and all(peca(t, *p) == a for p in q[1:]):
            return q
    return None


def cheio(t):
    return all(len(c) == LINS for c in t)


def nota(t):
    """Vantagem do bot: conta os quatros que só um dos lados ainda pode fechar."""
    n = 0
    for q in QUATROS:
        v = [peca(t, *p) for p in q]
        b, h = v.count("b"), v.count("v")
        if not h:
            n += b * b
        if not b:
            n -= h * h
    return n


def negamax(t, lado, prof, a, b):
    if linha_vencedora(t):  # quem acabou de jogar venceu
        return -1000 - prof, None
    if cheio(t):
        return 0, None
    if not prof:
        return (1 if lado == "b" else -1) * nota(t), None
    melhor = None
    for c in ORDEM:
        if len(t[c]) == LINS:
            continue
        t[c] += lado
        v = -negamax(t, "v" if lado == "b" else "b", prof - 1, -b, -a)[0]
        t[c] = t[c][:-1]
        if melhor is None or v > a:
            a, melhor = max(a, v), c
        if a >= b:
            break
    return a, melhor


def jogar(e, quem, col):
    """Aplica a jogada do visitante e a resposta do bot. Devolve o texto da resposta."""
    if e["fim"]:
        e["tabuleiro"], e["fim"], e["jogadas"] = [""] * COLS, "", []
    t = e["tabuleiro"]
    if len(t[col]) == LINS:
        return f"A coluna {col + 1} já está cheia. Volte ao perfil e escolha outra."
    t[col] += "v"
    e["jogadas"].append([quem, col + 1])
    if linha_vencedora(t):
        e["fim"] = quem
        e["placar"]["visitantes"] += 1
        e["campeoes"][quem] = e["campeoes"].get(quem, 0) + 1
        return "Quatro janelas em linha: **você venceu o bot!** Seu nome está no perfil. A próxima jogada abre uma partida nova."
    if not cheio(t):
        c = negamax(t, "b", PROFUNDIDADE, -9999, 9999)[1]
        t[c] += "b"
        e["jogadas"].append(["", c + 1])
        if linha_vencedora(t):
            e["fim"] = "o bot"  # com espaço, não colide com nenhum login
            e["placar"]["bot"] += 1
            return f"Você jogou na coluna {col + 1}, o bot respondeu na {c + 1} e fechou quatro em linha. A próxima jogada abre uma partida nova."
    if cheio(t):
        e["fim"] = "deu empate"
        e["placar"]["empates"] += 1
        return "O prédio encheu e ninguém fechou quatro em linha: empate. A próxima jogada abre uma partida nova."
    return f"Você jogou na coluna {col + 1} e o bot respondeu na {c + 1}. É a sua vez de novo."


def pessoa(login):
    return f'<a href="https://github.com/{login}">@{login}</a>'


def desenhar(e):
    t, venceu = e["tabuleiro"], linha_vencedora(e["tabuleiro"]) or []
    nomes = {"": ("apagada", "apagada"), "v": ("visitante", "do visitante"), "b": ("bot", "do bot")}
    corpo = "N%C3%A3o%20precisa%20escrever%20nada%3A%20%C3%A9%20s%C3%B3%20clicar%20em%20Create.%20O%20bot%20responde%20em%20cerca%20de%2030%20segundos."
    linhas = []
    for l in range(LINS - 1, -1, -1):
        s = ""
        for c in range(COLS):
            img, alt = nomes[peca(t, c, l)]
            img += "-venceu" if (c, l) in venceu else ""
            url = f"https://github.com/{REPO}/issues/new?title=ligue4%7C{c + 1}&body={corpo}"
            s += (f'<a href="{url}" title="Jogar na coluna {c + 1}"><img src="img/janela-{img}.svg" '
                  f'width="9%" align="top" alt="Coluna {c + 1}: janela {alt}"></a>')
        linhas.append(s)
    outra = "Clique em uma coluna para começar outra partida."
    if e["fim"] == "o bot":
        vez = f"O bot venceu esta. {outra}"
    elif e["fim"] == "deu empate":
        vez = f"Deu empate. {outra}"
    elif e["fim"]:
        vez = f"{pessoa(e['fim'])} venceu o bot! {outra}"
    elif e["jogadas"]:
        (quem, c), (_, resposta) = e["jogadas"][-2:]
        vez = f"{pessoa(quem)} jogou na coluna {c} e o bot respondeu na {resposta}. <b>É a sua vez.</b>"
    else:
        vez = "O prédio está todo apagado. <b>A primeira jogada é sua.</b>"
    p = e["placar"]
    placar = f"Visitantes {p['visitantes']} × {p['bot']} Bot"
    if p["empates"]:
        placar += f" (empates: {p['empates']})"
    campeoes = sorted(e["campeoes"].items(), key=lambda x: -x[1])[:5]
    if campeoes:
        placar += "<br>Quem já venceu o bot: " + ", ".join(f"{pessoa(q)} ({n})" for q, n in campeoes)
    return (f'<p align="center">{vez}</p>\n<p align="center">\n' + "<br>\n".join(linhas)
            + f'\n</p>\n<p align="center">{placar}</p>')


def salvar(e):
    ESTADO.write_text(json.dumps(e, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    ini, fim = "<!-- jogo -->", "<!-- /jogo -->"
    antes, resto = README.read_text(encoding="utf-8").split(ini)
    README.write_text(f"{antes}{ini}\n{desenhar(e)}\n{fim}{resto.split(fim)[1]}", encoding="utf-8", newline="\n")


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True, encoding="utf-8").stdout


def abertas():
    """Todas as jogadas pendentes, não só a que disparou a Action: o GitHub cancela execuções na fila."""
    for i in json.loads(gh("api", f"repos/{REPO}/issues?state=open&sort=created&direction=asc&per_page=100")):
        m = re.fullmatch(r"ligue4\|([1-7])", i["title"].strip())
        if m and "pull_request" not in i:
            yield i["number"], i["user"]["login"], int(m[1]) - 1


def teste():
    def com(*t):
        return {"tabuleiro": [*t] + [""] * (COLS - len(t)), "fim": "", "jogadas": [],
                "placar": dict(visitantes=0, bot=0, empates=0), "campeoes": {}}

    assert len(QUATROS) == 69
    assert linha_vencedora(com("vvvv")["tabuleiro"]) and not linha_vencedora(com("vvbv")["tabuleiro"])
    assert linha_vencedora(com("v", "bv", "bbv", "bbbv")["tabuleiro"])
    assert linha_vencedora(com("bbbv", "bbv", "bv", "v")["tabuleiro"])

    e = com("vvv", "bb")
    assert "venceu" in jogar(e, "ana", 0) and e["campeoes"] == {"ana": 1}
    jogar(e, "ana", 0)  # depois do fim, começa partida nova
    assert not e["fim"] and sum(map(len, e["tabuleiro"])) == 2

    e = com("vv", "bb")
    jogar(e, "ana", 0)
    assert e["tabuleiro"][0] == "vvvb", "o bot precisa bloquear"
    e = com("bbb", "vv", "v")
    jogar(e, "ana", 6)
    assert e["fim"] == "o bot", "o bot precisa fechar quando pode"
    e = com("vbvbvb")
    assert "cheia" in jogar(e, "ana", 0) and not e["jogadas"]

    for s in range(12):  # partidas inteiras sempre terminam
        random.seed(s)
        e = com()
        while not e["fim"]:
            desenhar(e)
            jogar(e, "ana", random.choice([c for c in range(COLS) if len(e["tabuleiro"][c]) < LINS]))
        desenhar(e)
    print("ok")


if __name__ == "__main__":
    if "--teste" in sys.argv:
        teste()
        sys.exit()
    e = json.loads(ESTADO.read_text(encoding="utf-8"))
    if "--responder" in sys.argv:
        for n, _, _ in abertas():
            if str(n) in e["respostas"]:
                volta = f"[Voltar ao tabuleiro](https://github.com/{REPO.split('/')[0]})"
                gh("issue", "close", str(n), "-R", REPO, "-c", f"{e['respostas'][str(n)]}\n\n{volta}")
    else:
        pendentes = list(abertas())
        e["respostas"] = {str(n): e["respostas"].get(str(n)) or jogar(e, quem, col) for n, quem, col in pendentes}
        salvar(e)
        print(f"{len(pendentes)} jogada(s)")
