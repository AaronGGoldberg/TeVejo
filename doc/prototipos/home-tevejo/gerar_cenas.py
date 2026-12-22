"""Gera as ilustrações da prévia da home no padrão visual do TeVejo.

As três pessoas (Lia, Caio e Rosa) saem de uma única função, para ficarem
idênticas em todas as cenas. Cores: paleta da marca (as mesmas dos mascotes).
Rostos: olhos em ponto, sorriso e bochechas, no traço simples dos mascotes. Textos: fonte Radio Canada, a do site.

Uso:  python gerar_cenas.py   (grava em imagens/)
"""
from pathlib import Path

PASTA = Path(__file__).parent / "imagens"

# ---- Paleta do TeVejo (mascotes + tokens do site) ----
AZUL = "#5AA6E1"
ROXO = "#635AE0"
ROXO_TINTA = "#4A42C4"
AMARELO = "#F5D170"
AMARELO_ESC = "#E2B547"
VERDE_MENTA = "#9DCFAA"
CORAL = "#E57373"
AGUA = "#5EE0CD"
MARROM = "#594822"
MARROM_ESC = "#6D5114"
TINTA = "#121214"
TEXTO = "#1D1A3A"
SUAVE = "#5B5A6B"
PAPEL = "#FFFCF7"
CORDAO = "#2F8F5B"
MADEIRA = "#D9B38C"
MADEIRA_ESC = "#C39A6E"

FONTE = "'Radio Canada', 'Segoe UI', Arial, sans-serif"

PESSOAS = {
    "lia": dict(pele="#8D5A3B", pele_esc="#7A4A2E", roupa=AMARELO, roupa_esc=AMARELO_ESC,
                cabelo="#2A2238", cordao=True),
    "caio": dict(pele="#E8B996", pele_esc="#D39F7B", roupa=AZUL, roupa_esc="#4790CC",
                 cabelo=MARROM_ESC, cordao=False),
    "rosa": dict(pele="#C68A5E", pele_esc="#A9714A", roupa=ROXO, roupa_esc="#5147C8",
                 cabelo="#CFCBD8", cordao=True),
}

# Onde ficam as mãos em cada pose (coordenadas locais; origem = base do pescoço).
# A mesa fica em y=118 local.
POSES = {
    "mesa": [(-50, 118), (50, 118)],
    "entalhar": [(-22, 116), (24, 110)],
    "apontar": [(-50, 118), (112, -46)],
    "celular": [(-50, 118), (74, 58)],
    "acenar": [(-50, 118), (104, -60)],
}


def _cabelo_atras(nome, c):
    if nome == "lia":
        return (f'<g fill="{c}"><circle cx="-30" cy="-80" r="22"/><circle cx="0" cy="-96" r="24"/>'
                f'<circle cx="30" cy="-80" r="22"/><circle cx="-40" cy="-54" r="17"/>'
                f'<circle cx="40" cy="-54" r="17"/></g>')
    if nome == "rosa":
        return (f'<path d="M-38-50Q-42-100 0-100Q42-100 38-50Z" fill="{c}"/>'
                f'<circle cx="0" cy="-106" r="17" fill="{c}"/>')
    return ""


def _cabelo_frente(nome, c):
    if nome == "caio":
        return f'<path d="M-36-62Q-34-104 0-104Q36-104 36-62Q24-86 0-84Q-20-86-36-62Z" fill="{c}"/>'
    if nome == "rosa":
        return f'<path d="M-35-58Q-36-96 0-96Q36-96 35-58Q30-80 0-80Q-30-80-35-58Z" fill="{c}"/>'
    if nome == "lia":
        # topo cheio, sem fresta de pele entre a franja e os cachos
        return (f'<path d="M-37-60Q-40-104 0-104Q40-104 37-60Q30-78 16-80Q0-74-16-80Q-30-78-37-60Z" fill="{c}"/>'
                f'<g fill="{c}"><circle cx="-20" cy="-84" r="14"/><circle cx="0" cy="-90" r="14"/><circle cx="20" cy="-84" r="14"/></g>')
    return ""


def _rosto():
    # olhos simples: dois pontinhos escuros (o olho grande do Gui fica só no mascote)
    return (f'<ellipse cx="-13" cy="-55" rx="3.4" ry="4.4" fill="{TINTA}"/>'
            f'<ellipse cx="13" cy="-55" rx="3.4" ry="4.4" fill="{TINTA}"/>'
            f'<path d="M-19-66Q-13-69-7-66M7-66Q13-69 19-66" fill="none" stroke="{TINTA}" stroke-width="2" '
            f'stroke-linecap="round" opacity=".55"/>'
            f'<path d="M-9-37Q0-30 9-37" fill="none" stroke="{TINTA}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<circle cx="-22" cy="-42" r="5" fill="{CORAL}" opacity=".35"/>'
            f'<circle cx="22" cy="-42" r="5" fill="{CORAL}" opacity=".35"/>')


def _braco(ombro_x, mao, cor):
    mx, my = mao
    # cotovelo puxado para fora, para o braço não atravessar o corpo
    sinal = -1 if ombro_x < 0 else 1
    cx = ombro_x + sinal * 34
    cy = (30 + my) / 2 + 20
    return (f'<path d="M{ombro_x} 30Q{cx} {cy} {mx} {my}" fill="none" stroke="{cor}" '
            f'stroke-width="26" stroke-linecap="round"/>')


def pessoa_corpo(nome, x, y, escala=1.0, pose="mesa", fones=False, oculos=None):
    """Tudo menos as mãos (que vão por cima da mesa, em pessoa_maos)."""
    p = PESSOAS[nome]
    oculos = (nome == "caio") if oculos is None else oculos
    m1, m2 = POSES[pose]
    s = [f'<g transform="translate({x} {y}) scale({escala})">']
    s.append(_cabelo_atras(nome, p["cabelo"]))
    s.append(f'<path d="M-72 140V44Q-72 8-38 6H38Q72 8 72 44V140Z" fill="{p["roupa"]}"/>')
    s.append(f'<rect x="-12" y="-20" width="24" height="30" rx="9" fill="{p["pele_esc"]}"/>')
    s.append(f'<ellipse cx="0" cy="-56" rx="36" ry="42" fill="{p["pele"]}"/>')
    s.append(_rosto())
    s.append(_cabelo_frente(nome, p["cabelo"]))
    if oculos:
        s.append(f'<g fill="none" stroke="{TEXTO}" stroke-width="3"><circle cx="-13" cy="-56" r="11"/>'
                 f'<circle cx="13" cy="-56" r="11"/><path d="M-2-56H2"/></g>')
    if fones:
        s.append(f'<path d="M-42-54Q-42-112 0-112Q42-112 42-54" fill="none" stroke="#2B2B3A" stroke-width="7"/>'
                 f'<rect x="-52" y="-70" width="18" height="30" rx="8" fill="#2B2B3A"/>'
                 f'<rect x="34" y="-70" width="18" height="30" rx="8" fill="#2B2B3A"/>')
    if p["cordao"]:
        s.append(f'<path d="M-26 8L0 62L26 8" fill="none" stroke="{CORDAO}" stroke-width="6" stroke-linejoin="round"/>'
                 f'<rect x="-15" y="58" width="30" height="34" rx="6" fill="{CORDAO}"/>'
                 f'<circle cy="75" r="10" fill="{AMARELO}"/><circle cy="75" r="4" fill="{MARROM}"/>')
    s.append(_braco(-60, m1, p["roupa_esc"]))
    s.append(_braco(60, m2, p["roupa_esc"]))
    s.append("</g>")
    return "".join(s)


def pessoa_maos(nome, x, y, escala=1.0, pose="mesa", segurando=None):
    """Mãos (e o que seguram), desenhadas depois da mesa."""
    p = PESSOAS[nome]
    (ax, ay), (bx, by) = POSES[pose]
    s = [f'<g transform="translate({x} {y}) scale({escala})">']
    if segurando == "goiva":
        s.append(f'<path d="M24 110L48 84" stroke="{MARROM_ESC}" stroke-width="9" stroke-linecap="round"/>'
                 f'<path d="M20 114L8 124" stroke="#8C8AA8" stroke-width="4" stroke-linecap="round"/>')
    if segurando == "rolo":
        s.append(f'<rect x="-64" y="112" width="58" height="18" rx="9" fill="{TEXTO}"/>'
                 f'<path d="M-35 112V96" stroke="{MARROM_ESC}" stroke-width="8" stroke-linecap="round"/>')
    if segurando == "celular":
        s.append(f'<rect x="54" y="0" width="46" height="78" rx="9" fill="{TEXTO}" transform="rotate(10 77 39)"/>'
                 f'<rect x="59" y="7" width="36" height="62" rx="5" fill="{AMARELO}" transform="rotate(10 77 39)"/>')
    for hx, hy in ((ax, ay), (bx, by)):
        s.append(f'<circle cx="{hx}" cy="{hy}" r="13" fill="{p["pele"]}"/>')
    s.append("</g>")
    return "".join(s)


def mesa(y, x0=0, x1=800, cor=MADEIRA, borda=MADEIRA_ESC, altura=None):
    altura = altura if altura is not None else 600 - y
    return (f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="{altura}" fill="{cor}"/>'
            f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="12" fill="{borda}"/>')


def texto(x, y, conteudo, tam=20, peso=600, cor=TEXTO, ancora="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{ancora}" font-family="{FONTE}" '
            f'font-size="{tam}" font-weight="{peso}" fill="{cor}">{conteudo}</text>')


def girassol(cx, cy, r, cor=AMARELO, miolo=MARROM, petalas=10):
    s = [f'<g transform="translate({cx} {cy})">']
    for i in range(petalas):
        s.append(f'<ellipse cx="0" cy="{-r * 1.45:.1f}" rx="{r * 0.42:.1f}" ry="{r * 0.62:.1f}" '
                 f'fill="{cor}" transform="rotate({i * 360 / petalas:.0f})"/>')
    s.append(f'<circle r="{r}" fill="{miolo}"/></g>')
    return "".join(s)


def svg(rotulo, fundo, corpo):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600" role="img" '
            f'aria-label="{rotulo}"><rect width="800" height="600" fill="{fundo}"/>{corpo}</svg>\n')


def janela(x, y, w, h, vidro="#D6ECF5", moldura="#FFFFFF"):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{vidro}"/>'
            f'<path d="M{x + w / 2} {y}V{y + h}M{x} {y + h / 2}H{x + w}" stroke="{moldura}" stroke-width="10"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="none" stroke="{moldura}" stroke-width="10"/>')


# ------------------------------------------------------------------ cenas

def cena_oficina():
    c = []
    c.append(janela(40, 50, 180, 230))
    c.append(f'<rect x="572" y="56" width="168" height="200" rx="6" fill="{PAPEL}" stroke="#E6DCC6" stroke-width="6"/>')
    c.append(girassol(656, 156, 22))
    c.append(pessoa_corpo("lia", 200, 330, pose="entalhar", fones=True))
    c.append(pessoa_corpo("caio", 400, 320, pose="mesa"))
    c.append(pessoa_corpo("rosa", 600, 330, pose="mesa"))
    c.append(mesa(448))
    c.append(f'<rect x="150" y="470" width="110" height="78" rx="4" fill="{TEXTO}"/>'
             f'<path d="M166 492H240M166 510H226M166 528H244" stroke="#7D79B0" stroke-width="4" stroke-linecap="round"/>')
    c.append(f'<rect x="340" y="474" width="120" height="84" rx="4" fill="{PAPEL}" transform="rotate(-3 400 516)"/>'
             f'<path d="M362 520Q400 486 438 520" fill="none" stroke="{TEXTO}" stroke-width="4" stroke-linecap="round"/>')
    c.append(f'<rect x="540" y="474" width="130" height="80" rx="4" fill="{PAPEL}" transform="rotate(3 605 514)"/>')
    c.append(girassol(605, 514, 12, cor=ROXO, miolo=AMARELO, petalas=8))
    c.append(pessoa_maos("lia", 200, 330, pose="entalhar", segurando="goiva"))
    c.append(pessoa_maos("caio", 400, 320, pose="mesa"))
    c.append(pessoa_maos("rosa", 600, 330, pose="mesa"))
    return svg("Oficina de gravura: Lia, Caio e Rosa trabalham na mesma mesa, cada um do seu jeito",
               "#FFF6E6", "".join(c))


def cena_silencio():
    c = []
    c.append(janela(40, 40, 300, 300))
    c.append(f'<g fill="{VERDE_MENTA}"><circle cx="90" cy="318" r="40"/><circle cx="150" cy="330" r="30"/><circle cx="300" cy="320" r="38"/></g>')
    # placa
    c.append(f'<rect x="392" y="70" width="200" height="86" rx="14" fill="#FFFFFF" stroke="{CORDAO}" stroke-width="4"/>')
    c.append(texto(492, 108, "Canto calmo", tam=26, peso=700, cor="#1E5C3B"))
    c.append(texto(492, 138, "fale baixinho aqui", tam=18, peso=500, cor=CORDAO))
    # resto da sala, ao fundo
    c.append(f'<g opacity=".3" fill="#8FA196"><rect x="600" y="330" width="200" height="120"/>'
             f'<circle cx="650" cy="270" r="30"/><path d="M606 340Q606 300 650 300Q694 300 694 340Z"/>'
             f'<circle cx="752" cy="270" r="30"/><path d="M708 340Q708 300 752 300Q796 300 796 340Z"/></g>')
    c.append(f'<g fill="none" stroke="#8FA196" stroke-width="5" stroke-linecap="round">'
             f'<path d="M580 250Q560 272 580 294" opacity=".5"/><path d="M548 234Q518 272 548 310" opacity=".3"/>'
             f'<path d="M516 218Q476 272 516 326" opacity=".14"/></g>')
    # planta
    c.append(f'<g transform="translate(470 420)"><rect x="-26" y="0" width="52" height="46" rx="8" fill="{CORAL}"/>'
             f'<g fill="{CORDAO}"><ellipse cx="-16" cy="-20" rx="12" ry="26" transform="rotate(-25 -16 -20)"/>'
             f'<ellipse cx="0" cy="-30" rx="12" ry="30"/><ellipse cx="16" cy="-20" rx="12" ry="26" transform="rotate(25 16 -20)"/></g></g>')
    c.append(pessoa_corpo("lia", 260, 330, pose="entalhar", fones=True))
    c.append(mesa(448, 90, 560, altura=24))
    c.append(f'<rect x="120" y="472" width="18" height="128" fill="{MADEIRA_ESC}"/><rect x="512" y="472" width="18" height="128" fill="{MADEIRA_ESC}"/>')
    c.append(f'<rect x="196" y="430" width="120" height="26" rx="3" fill="{TEXTO}"/>')
    c.append(pessoa_maos("lia", 260, 330, pose="entalhar", segurando="goiva"))
    return svg("Lia trabalha de fones numa mesa perto da janela, longe do barulho do resto da sala",
               "#EAF5EE", "".join(c))


def _etapa(cx, n, nome, estado, icone):
    ativo = estado == "agora"
    feito = estado == "feito"
    fundo = AZUL if ativo else "#FFFFFF"
    traco = "none" if ativo else "#CFE1F3"
    cor_txt = "#FFFFFF" if ativo else TEXTO
    tracejado = ' stroke-dasharray="10 8"' if estado == "depois" else ""
    s = [f'<g transform="translate({cx} 168)">',
         f'<rect x="-76" y="-112" width="152" height="210" rx="18" fill="{fundo}" stroke="{traco}" stroke-width="3"{tracejado}/>',
         icone,
         texto(0, 50, nome, tam=24, peso=700, cor=cor_txt),
         texto(0, 80, f"{n} · {estado}", tam=17, peso=500, cor=("#EAF3FB" if ativo else SUAVE))]
    if feito:
        s.append(f'<circle cx="52" cy="-88" r="16" fill="{CORDAO}"/>'
                 f'<path d="M44-88L50-82L60-94" fill="none" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>')
    s.append("</g>")
    return "".join(s)


def cena_etapas():
    c = []
    c.append(f'<rect x="36" y="36" width="728" height="276" rx="22" fill="{PAPEL}" stroke="#CFE1F3" stroke-width="4"/>')
    ic_desenhar = (f'<rect x="-36" y="-76" width="72" height="62" rx="6" fill="#FFFFFF" stroke="{TEXTO}" stroke-width="3"/>'
                   f'<path d="M-22-30Q-4-62 22-42" fill="none" stroke="{TEXTO}" stroke-width="3.5" stroke-linecap="round"/>'
                   f'<path d="M14-22L44-56L52-48L22-14Z" fill="{AMARELO}" stroke="{TEXTO}" stroke-width="3" stroke-linejoin="round"/>')
    ic_entalhar = (f'<rect x="-40" y="-66" width="80" height="52" rx="6" fill="{TEXTO}"/>'
                   f'<path d="M-26-48H8M-26-32H22" stroke="#8C88B8" stroke-width="5" stroke-linecap="round"/>'
                   f'<path d="M18-58L50-86" stroke="{MARROM_ESC}" stroke-width="11" stroke-linecap="round"/>')
    ic_entintar = (f'<rect x="-42" y="-44" width="84" height="34" rx="6" fill="{TEXTO}"/>'
                   f'<rect x="-40" y="-74" width="80" height="24" rx="12" fill="#FFFFFF"/>'
                   f'<rect x="-6" y="-96" width="12" height="26" rx="5" fill="#FFFFFF" opacity=".8"/>')
    ic_imprimir = (f'<rect x="-36" y="-80" width="72" height="66" rx="5" fill="#FFFFFF" stroke="{TEXTO}" stroke-width="3"/>'
                   + girassol(0, -47, 9, cor=AZUL, miolo=AMARELO, petalas=8))
    c.append(_etapa(124, 1, "Desenhar", "feito", ic_desenhar))
    c.append(_etapa(308, 2, "Entalhar", "feito", ic_entalhar))
    c.append(_etapa(492, 3, "Entintar", "agora", ic_entintar))
    c.append(_etapa(676, 4, "Imprimir", "depois", ic_imprimir))
    c.append(f'<path d="M84 334H716" stroke="#CFE1F3" stroke-width="8" stroke-linecap="round"/>'
             f'<path d="M84 334H492" stroke="{AZUL}" stroke-width="8" stroke-linecap="round"/>'
             f'<circle cx="492" cy="334" r="12" fill="{AZUL}"/>')
    c.append(pessoa_corpo("caio", 560, 470, escala=0.92, pose="apontar"))
    c.append(mesa(560, 0, 800, altura=40))
    c.append(pessoa_maos("caio", 560, 470, escala=0.92, pose="apontar"))
    # folha de apoio na mesa
    c.append(f'<g transform="translate(130 452) rotate(-5)"><rect width="190" height="120" rx="10" fill="#FFFFFF" stroke="#CFE1F3" stroke-width="3"/>'
             f'<g fill="{AZUL}"><rect x="18" y="20" width="32" height="32" rx="6"/><rect x="60" y="20" width="32" height="32" rx="6"/>'
             f'<rect x="102" y="20" width="32" height="32" rx="6" opacity=".55"/><rect x="144" y="20" width="32" height="32" rx="6" opacity=".25"/></g>'
             + texto(18, 84, "Minha folha de etapas", tam=16, peso=600, cor=SUAVE, ancora="start") + '</g>')
    return svg("Caio acompanha num painel as quatro etapas da gravura: desenhar, entalhar, entintar e imprimir; está na terceira",
               "#EAF3FB", "".join(c))


def cena_aviso():
    c = []
    # mapa
    c.append(f'<g transform="translate(440 52)"><rect width="320" height="262" rx="18" fill="#FFFFFF" stroke="#F0DCA6" stroke-width="4"/>'
             f'<g stroke="#E8CB7E" stroke-width="3"><rect x="24" y="24" width="116" height="84" rx="10" fill="#FBF0D2"/>'
             f'<rect x="180" y="24" width="116" height="84" rx="10" fill="#FBF0D2"/>'
             f'<rect x="180" y="156" width="116" height="82" rx="10" fill="{AMARELO}"/></g>'
             + texto(82, 74, "Sala 2", tam=20, peso=700, cor=MARROM_ESC)
             + texto(238, 74, "Café", tam=20, peso=700, cor=MARROM_ESC)
             + texto(238, 204, "Sala 4", tam=22, peso=700, cor=TEXTO)
             + f'<path d="M82 108V196H176" fill="none" stroke="{TEXTO}" stroke-width="4" stroke-dasharray="10 8" stroke-linecap="round"/>'
               f'<path d="M166 188L178 196L166 204" fill="none" stroke="{TEXTO}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
               f'<circle cx="82" cy="108" r="8" fill="{TEXTO}"/></g>')
    c.append(pessoa_corpo("rosa", 230, 350, escala=1.05, pose="celular"))
    c.append(mesa(500, 0, 800, altura=100))
    c.append(pessoa_maos("rosa", 230, 350, escala=1.05, pose="celular", segurando="celular"))
    # balão do aviso, ligado ao celular
    c.append(f'<g transform="translate(372 352)">'
             f'<path d="M0 40L-36 64L-8 72Z" fill="#FFFFFF"/>'
             f'<rect x="-10" y="0" width="300" height="196" rx="20" fill="#FFFFFF" stroke="{AMARELO}" stroke-width="4"/>'
             + texto(14, 40, "AVISO · AMANHÃ", tam=17, peso=700, cor="#9A6A0E", ancora="start")
             + texto(14, 78, "Mudança de sala", tam=28, peso=700, cor=TEXTO, ancora="start")
             + texto(14, 112, "A oficina passa para a", tam=19, peso=500, cor=SUAVE, ancora="start")
             + texto(14, 138, "Sala 4, no térreo, às 14h.", tam=19, peso=500, cor=SUAVE, ancora="start")
             + texto(14, 174, "Ver o caminho →", tam=19, peso=700, cor=ROXO_TINTA, ancora="start")
             + '</g>')
    return svg("Rosa recebe no celular, na véspera, o aviso de que a oficina muda para a Sala 4, com o mapa do caminho",
               "#FDF5E2", "".join(c))


def cena_varal():
    c = []
    c.append(f'<path d="M0 70Q400 150 800 70" fill="none" stroke="{SUAVE}" stroke-width="4"/>')

    def quadro(x, y, rot, desenho):
        return (f'<g transform="translate({x} {y}) rotate({rot})">'
                f'<rect x="-8" y="-12" width="16" height="26" rx="3" fill="{CORAL}"/>'
                f'<rect x="-80" y="0" width="160" height="196" rx="4" fill="#FFFFFF" stroke="#E2D9EE" stroke-width="3"/>'
                f'{desenho}</g>')
    c.append(quadro(180, 106, -3, girassol(0, 98, 20, cor=AMARELO_ESC, miolo=TEXTO)))
    c.append(quadro(400, 126, 0,
                    f'<circle cx="32" cy="58" r="22" fill="{AMARELO}"/>'
                    f'<g fill="none" stroke="{AZUL}" stroke-width="8" stroke-linecap="round">'
                    f'<path d="M-60 108Q-40 90-20 108T20 108T60 108"/><path d="M-60 138Q-40 120-20 138T20 138T60 138"/>'
                    f'<path d="M-60 168Q-40 150-20 168T20 168T60 168"/></g>'))
    c.append(quadro(620, 106, 3,
                    f'<path d="M-50 98L0 50L50 98V168H-50Z" fill="{ROXO}"/>'
                    f'<rect x="-16" y="110" width="32" height="32" fill="#FFFFFF"/>'
                    f'<path d="M0 110V142M-16 126H16" stroke="{ROXO}" stroke-width="4"/>'))
    for nome, x, pose in (("lia", 210, "mesa"), ("caio", 400, "acenar"), ("rosa", 590, "mesa")):
        c.append(pessoa_corpo(nome, x, 470, escala=0.82, pose=pose))
    c.append(mesa(566, 0, 800, altura=34, cor="#E9E1F5", borda="#DCD2EE"))
    for nome, x, pose in (("lia", 210, "mesa"), ("caio", 400, "acenar"), ("rosa", 590, "mesa")):
        c.append(pessoa_maos(nome, x, 470, escala=0.82, pose=pose))
    return svg("As três gravuras secam num varal: um girassol, ondas do mar e uma casa; Lia, Caio e Rosa estão logo abaixo",
               "#F4F1FD", "".join(c))


if __name__ == "__main__":
    PASTA.mkdir(exist_ok=True)
    for nome, fn in (("oficina", cena_oficina), ("silencio", cena_silencio), ("etapas", cena_etapas),
                     ("aviso", cena_aviso), ("varal", cena_varal)):
        (PASTA / f"{nome}.svg").write_text(fn(), encoding="utf-8")
        print("ok", nome)
