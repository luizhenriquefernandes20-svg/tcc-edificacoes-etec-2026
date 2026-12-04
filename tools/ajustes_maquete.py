# Corrige a posição das peças que o export do Revit deixou fora do lugar,
# acrescenta os acabamentos que a vista 3D não trouxe e define as cores.
#
# Uso:  python tools/ajustes_maquete.py assets/model/espaco-gourmet-pergolado.glb
#
# Roda uma vez só sobre o GLB gerado por stl_para_glb.py: o arquivo fica
# marcado (asset.extras.ajustes) e uma segunda passada é recusada, para nada
# ser deslocado duas vezes. Se o modelo for exportado de novo, rode outra vez.
#
# Sistema do GLB, em metros: X ao longo da frente (laje de -1,58 a 2,54),
# Y para cima (topo da laje em 0,30), Z da frente do pergolado (-4,50) até a
# parede do fundo (face interna 3,63, face externa 3,85, fim da laje 3,84).
#
# Cada deslocamento abaixo tem uma referência física no próprio modelo ou nos
# desenhos do projeto — nenhum é estético:
#
#   Bancadas do fundo e churrasqueira  Z -0,50
#       Vinham espelhadas para fora da parede do fundo: começavam na face
#       interna (3,63) e saíam 0,50 m para trás, além da laje. Recuadas, encostam
#       na parede. A peça fina da camada Pisos (x 0,65, z 3,12-3,62) já estava
#       exatamente nessa posição, o que confirma o valor.
#   Cuba e torneira                    Z -0,925
#       Encaixa a cuba no recorte que a bancada tem para ela.
#   Pilares roliços                    X +1,425  Z -1,905, topo até 3,115
#       Estavam 0,9 m fora da laje. O vão entre eles (3,07 m) é o mesmo dos
#       postes do pergolado; X +1,425 os põe nessas mesmas linhas. Em Z vão para
#       baixo da viga da frente da cobertura (z 1,13), que é o que eles
#       sustentam, e o topo é esticado até tocar a viga (fundo em 3,112).
#   Banquetas                          X +1,425  Y +0,29  Z -2,55
#       Estavam enterradas 29 cm no piso e dentro da parede. Vão para o piso,
#       em frente ao balcão de 1,00 m (face em z 1,35), sob a cobertura.
#   Pendentes                          X +1,425  Y +0,26  Z -2,79
#       Penduram na viga da frente. A elevação do projeto dá 1,00 de bancada +
#       0,80 até o pendente + 1,02 até a viga = 3,12 m acima do zero (0,30):
#       com Y +0,26 o cabo toca a viga e a cúpula fica a 0,80 do balcão.

import sys, json, struct

GLB = sys.argv[1] if len(sys.argv) > 1 else 'assets/model/espaco-gourmet-pergolado.glb'


# ---------------------------------------------------------------------------
# Leitura
# ---------------------------------------------------------------------------

def ler(caminho):
    d = open(caminho, 'rb').read()
    n = struct.unpack_from('<I', d, 12)[0]
    g = json.loads(d[20:20 + n])
    b = d[20 + n + 8:]

    def acc(i):
        a = g['accessors'][i]
        v = g['bufferViews'][a['bufferView']]
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        if a['type'] == 'VEC3':
            return [list(struct.unpack_from('<fff', b, o + 12 * k)) for k in range(a['count'])]
        f = {5121: '<B', 5123: '<H', 5125: '<I'}[a['componentType']]
        s = struct.calcsize(f)
        return [struct.unpack_from(f, b, o + s * k)[0] for k in range(a['count'])]

    malhas = {}
    for m in g['meshes']:
        p = m['primitives'][0]
        malhas[m['name']] = dict(
            pos=acc(p['attributes']['POSITION']),
            nor=acc(p['attributes']['NORMAL']),
            idx=acc(p['indices']),
        )
    return g, malhas


# ---------------------------------------------------------------------------
# Operações sobre malhas
# ---------------------------------------------------------------------------

def mover(m, dx=0.0, dy=0.0, dz=0.0, so=None):
    """Desloca os vértices; com `so`, só os que passarem no teste."""
    for p in m['pos']:
        if so is None or so(p):
            p[0] += dx; p[1] += dy; p[2] += dz


def separar(m, criterio):
    """Divide a malha em duas pelo centro de cada triângulo: (sim, não)."""
    partes = ({'pos': [], 'nor': [], 'idx': []}, {'pos': [], 'nor': [], 'idx': []})
    mapas = ({}, {})
    idx = m['idx']
    for t in range(0, len(idx), 3):
        tri = idx[t:t + 3]
        c = [sum(m['pos'][i][k] for i in tri) / 3 for k in range(3)]
        lado = 0 if criterio(c, [m['pos'][i] for i in tri]) else 1
        dst, mapa = partes[lado], mapas[lado]
        for i in tri:
            if i not in mapa:
                mapa[i] = len(dst['pos'])
                dst['pos'].append(list(m['pos'][i]))
                dst['nor'].append(list(m['nor'][i]))
            dst['idx'].append(mapa[i])
    return partes


def juntar(*ms):
    out = {'pos': [], 'nor': [], 'idx': []}
    for m in ms:
        base = len(out['pos'])
        out['pos'] += m['pos']; out['nor'] += m['nor']
        out['idx'] += [i + base for i in m['idx']]
    return out


def caixa(x0, x1, y0, y1, z0, z1):
    """Paralelepípedo com normais por face."""
    m = {'pos': [], 'nor': [], 'idx': []}
    faces = [
        ((1, 0, 0),  [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)]),
        ((-1, 0, 0), [(x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (x0, y0, z0)]),
        ((0, 1, 0),  [(x0, y1, z0), (x0, y1, z1), (x1, y1, z1), (x1, y1, z0)]),
        ((0, -1, 0), [(x0, y0, z1), (x0, y0, z0), (x1, y0, z0), (x1, y0, z1)]),
        ((0, 0, 1),  [(x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (x0, y0, z1)]),
        ((0, 0, -1), [(x0, y0, z0), (x0, y1, z0), (x1, y1, z0), (x1, y0, z0)]),
    ]
    for n, q in faces:
        b = len(m['pos'])
        for v in q:
            m['pos'].append(list(v)); m['nor'].append(list(n))
        m['idx'] += [b, b + 1, b + 2, b, b + 2, b + 3]
    return m


# ---------------------------------------------------------------------------
# Materiais
# ---------------------------------------------------------------------------

def lin(cor):
    n = int(cor.lstrip('#'), 16)
    s = [((n >> d) & 255) / 255 for d in (16, 8, 0)]
    return [round(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4, 4) for c in s]


MATERIAIS = {
    # nome: (cor sRGB, metálico, rugosidade, emissão)
    'Pilar de eucalipto':  ('#6e4529', 0.0, 0.80, None),
    'Madeira do pergolado': ('#8f5e38', 0.0, 0.78, None),
    'Telha metálica':      ('#4f565c', 0.55, 0.42, None),
    'Alvenaria':           ('#ece4d6', 0.0, 0.92, None),
    'Piso de concreto':    ('#a9a49b', 0.0, 0.95, None),
    'Tijolo refratário':   ('#a4532f', 0.0, 0.93, None),
    'Cimento queimado':    ('#8f8b84', 0.0, 0.55, None),
    'Granito':             ('#2b2c2e', 0.0, 0.25, None),
    'Azulejo':             ('#d6e2d8', 0.0, 0.22, None),
    'Rejunte':             ('#bfc3bd', 0.0, 0.90, None),
    'Fuligem':             ('#1c1a19', 0.0, 1.00, None),
    'Aço da grelha':       ('#5d6064', 0.85, 0.45, None),
    'Inox':                ('#c4c7ca', 0.90, 0.28, None),
    'Louça':               ('#f2f1ea', 0.0, 0.18, None),
    'Metal cromado':       ('#d7dadd', 0.95, 0.15, None),
    'Aço das banquetas':   ('#2f3437', 0.45, 0.50, None),
    'Pendente':            ('#1d1d20', 0.50, 0.40, None),
    'Lâmpada':             ('#fff1d6', 0.0, 0.50, '#ffd9a0'),
}


# ---------------------------------------------------------------------------

def main():
    g, M = ler(GLB)
    if g.get('asset', {}).get('extras', {}).get('ajustes'):
        print('este GLB já recebeu os ajustes; refaça a partir do stl_para_glb.py')
        return 1

    pecas = []   # (nome do material, malha)

    # --- posições -----------------------------------------------------------
    pil = M['Pilares estruturais']
    mover(pil, so=lambda p: p[1] > 2.9, dy=3.115 - 2.97)   # topo até a viga
    mover(pil, dx=1.425, dz=-1.905)

    mov = M['Mobiliário'];  mover(mov, dx=1.425, dy=0.29, dz=-2.55)
    lum = M['Luminárias'];  mover(lum, dx=1.425, dy=0.26, dz=-2.79)
    hid = M['Peças hidrossanitárias']; mover(hid, dz=-0.925)

    gen = M['Modelos genéricos']
    mover(gen, dz=-0.50, so=lambda p: p[2] > 3.0)          # só o que está no fundo

    # --- separação de materiais ---------------------------------------------
    # churrasqueira (no fundo, x > 1,20) x bancadas e balcão
    churr, banc = separar(gen, lambda c, t: c[0] > 1.20 and c[2] > 2.5)
    tampa, churr = separar(churr, lambda c, t: min(p[1] for p in t) >= 3.34)
    # tampo da bancada da cuba: faces de cima da peça x -0,91..0,29 do fundo
    granito, banc = separar(banc, lambda c, t: c[2] > 3.0 and c[0] < 0.295
                            and min(p[1] for p in t) >= 1.14)
    louca, cromo = separar(hid, lambda c, t: c[1] < 1.15)

    pecas += [
        ('Pilar de eucalipto', pil),
        ('Madeira do pergolado', M['Quadro estrutural']),
        ('Telha metálica', M['Telhados']),
        ('Alvenaria', M['Paredes']),
        ('Piso de concreto', M['Pisos']),
        ('Tijolo refratário', churr),
        ('Inox', tampa),
        ('Cimento queimado', banc),
        ('Granito', granito),
        ('Louça', louca),
        ('Metal cromado', cromo),
        ('Aço das banquetas', mov),
        ('Pendente', lum),
    ]

    # --- acabamentos que a vista 3D não trouxe ------------------------------
    # Azulejo até 1,50 m do piso (y 1,80) atrás das duas bancadas do fundo,
    # peças de 20 x 20 cm sobre uma base de rejunte.
    x0, x1, y0, y1 = -0.91, 1.19, 1.15, 1.80
    face = 3.63
    pecas.append(('Rejunte', caixa(x0, x1, y0, y1, face - 0.006, face)))
    ladrilhos, passo, junta = [], 0.20, 0.004
    # fiadas contadas de cima para baixo: a peça cortada fica junto ao tampo
    x = x0
    while x < x1 - 0.01:
        y = y1
        while y > y0 + 0.01:
            ladrilhos.append(caixa(x + junta / 2, min(x + passo, x1) - junta / 2,
                                   max(y - passo, y0) + junta / 2, y - junta / 2,
                                   face - 0.010, face - 0.006))
            y -= passo
        x += passo
    pecas.append(('Azulejo', juntar(*ladrilhos)))

    # Fornalha: a boca (x 1,31-1,91, y 1,15-1,60) atravessa a parede da frente
    # da churrasqueira (z 2,96-3,10); atrás dela, o miolo escuro de fuligem.
    # A grelha fica na boca, com barras no sentido da profundidade.
    pecas.append(('Fuligem', caixa(1.31, 1.91, 1.15, 1.60, 3.10, 3.50)))
    barras = [caixa(1.335 + i * 0.04, 1.343 + i * 0.04, 1.300, 1.308, 2.975, 3.10)
              for i in range(14)]
    barras += [caixa(1.32, 1.90, 1.292, 1.300, z, z + 0.01) for z in (2.975, 3.09)]
    pecas.append(('Aço da grelha', juntar(*barras)))

    # Lâmpadas acesas dentro das cúpulas dos pendentes (base em y 2,09).
    pecas.append(('Lâmpada', juntar(
        caixa(0.765, 0.865, 2.095, 2.115, 1.08, 1.18),
        caixa(-0.005, 0.095, 2.095, 2.115, 1.08, 1.18),
    )))

    escrever(g, pecas, GLB)
    print('ajustes aplicados em', GLB)
    return 0


# ---------------------------------------------------------------------------
# Escrita
# ---------------------------------------------------------------------------

def escrever(antigo, pecas, caminho):
    buf = bytearray()
    acessores, views, malhas, nos, materiais, ids = [], [], [], [], [], {}

    def bloco(dados, alvo=None):
        while len(buf) % 4:
            buf.append(0)
        ini = len(buf); buf.extend(dados)
        v = dict(buffer=0, byteOffset=ini, byteLength=len(dados))
        if alvo: v['target'] = alvo
        views.append(v)
        return len(views) - 1

    for nome, m in pecas:
        if not m['idx']:
            continue
        if nome not in ids:
            cor, metal, rug, emi = MATERIAIS[nome]
            mt = dict(name=nome, pbrMetallicRoughness=dict(
                baseColorFactor=lin(cor) + [1.0], metallicFactor=metal, roughnessFactor=rug))
            if emi:
                mt['emissiveFactor'] = lin(emi)
            ids[nome] = len(materiais); materiais.append(mt)

        pos, nor, idx = m['pos'], m['nor'], m['idx']
        vp = bloco(b''.join(struct.pack('<fff', *p) for p in pos), 34962)
        acessores.append(dict(bufferView=vp, componentType=5126, count=len(pos), type='VEC3',
                              min=[min(p[i] for p in pos) for i in range(3)],
                              max=[max(p[i] for p in pos) for i in range(3)]))
        ap = len(acessores) - 1
        vn = bloco(b''.join(struct.pack('<fff', *n) for n in nor), 34962)
        acessores.append(dict(bufferView=vn, componentType=5126, count=len(nor), type='VEC3'))
        an = len(acessores) - 1
        u32 = len(pos) > 65535
        vi = bloco(b''.join(struct.pack('<I' if u32 else '<H', i) for i in idx), 34963)
        acessores.append(dict(bufferView=vi, componentType=5125 if u32 else 5123,
                              count=len(idx), type='SCALAR'))
        ai = len(acessores) - 1

        malhas.append(dict(name=nome, primitives=[dict(
            attributes=dict(POSITION=ap, NORMAL=an), indices=ai, material=ids[nome])]))
        nos.append(dict(name=nome, mesh=len(malhas) - 1))

    asset = dict(antigo.get('asset', {'version': '2.0'}))
    asset.setdefault('extras', {})['ajustes'] = 'tools/ajustes_maquete.py'
    gltf = dict(asset=asset, scene=0, scenes=[dict(nodes=list(range(len(nos))))],
                nodes=nos, meshes=malhas, materials=materiais,
                accessors=acessores, bufferViews=views,
                buffers=[dict(byteLength=len(buf))])
    txt = json.dumps(gltf, ensure_ascii=False, separators=(',', ':')).encode('utf-8')
    txt += b' ' * ((4 - len(txt) % 4) % 4)
    while len(buf) % 4:
        buf.append(0)
    with open(caminho, 'wb') as f:
        f.write(b'glTF')
        f.write(struct.pack('<II', 2, 12 + 8 + len(txt) + 8 + len(buf)))
        f.write(struct.pack('<I', len(txt))); f.write(b'JSON'); f.write(txt)
        f.write(struct.pack('<I', len(buf))); f.write(b'BIN\0'); f.write(buf)


if __name__ == '__main__':
    sys.exit(main())
