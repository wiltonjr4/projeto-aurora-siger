"""Aurora Siger | Fase 04 | SIGIC. Simulação acadêmica de uma smart grid.
Execute: python codigo_fonte.py (ou --demo para uma demonstração automática).
Dados hipotéticos; cada cenário representa um intervalo independente de 1 h.
"""
import math
import sys

# Dicionário de módulos; tuplas representam os parâmetros fixos de cada instalação.
# Nome, origem na Fase 02, demanda (kWh), prioridade, capacidade, unidade,
# intervalo de comunicação (min), status inicial.
MODULOS = {
    'ENE': ('Armazenamento de energia', 'AS-002', 0, 1, 100, 'kWh', 1, 'ativo'),
    'HAB': ('Habitação', 'AS-005', 20, 1, 120, 'L de água', 5, 'ativo'),
    'OXI': ('Produção de oxigênio', 'AS-004', 16, 1, 80, 'kg de O2', 1, 'ativo'),
    'MED': ('Suporte médico', 'AS-006', 6, 1, 30, 'kg de suprimentos', 2, 'ativo'),
    'CTR': ('Centro de controle', 'AS-003', 6, 1, 500, 'GB', 1, 'ativo'),
    'COM': ('Comunicação', 'AS-001', 8, 1, 200, 'GB', 1, 'ativo'),
    'AGR': ('Agricultura', 'AS-004', 10, 2, 200, 'L de água', 10, 'ativo'),
    'LAB': ('Laboratório científico', 'AS-007', 8, 3, 50, 'kg de amostras', 15, 'ativo'),
}
ORIGEM = 'ENE'
K = 0.00002  # 1/(m*kWh), coeficiente hipotético de perda
EPS = 1e-8
RESERVA_PROTEGIDA = 25  # kWh; preservada para P1, salvo necessidade crítica
# Lista de tuplas: vértice A, vértice B, distância em metros. Grafo não direcionado.
CONEXOES = [
    ('ENE', 'CTR', 60), ('ENE', 'HAB', 80), ('HAB', 'OXI', 40),
    ('ENE', 'OXI', 100), ('ENE', 'AGR', 90), ('AGR', 'OXI', 65),
    ('CTR', 'COM', 55), ('CTR', 'MED', 80), ('ENE', 'MED', 160),
    ('MED', 'COM', 70), ('COM', 'LAB', 65), ('HAB', 'AGR', 75),
]
# Geração total e reserva inicial reaproveitadas da Fase 03, em kWh.
# Cada tupla: geração, reserva, conexões indisponíveis, módulos em manutenção.
CENARIOS = {
    'nominal': (77.2, 60, [], []),
    'economia': (49.6, 45, [], []),
    'contingencia': (29.4, 15, [], []),
    'alerta_critico': (19.4, 5, [], []),
    'excedente': (120, 95, [], []),
    'falha_rota': (77.2, 60, [('CTR', 'MED')], []),
    'isolamento': (77.2, 60, [('COM', 'LAB')], []),
    'manutencao': (77.2, 60, [], ['AGR']),
}


def criar_rede(conexoes=None, falhas=(), manutencao=()):
    """Lista de adjacência: dicionário de listas (vizinho, distância)."""
    if conexoes is None:
        conexoes = CONEXOES
    if any(m not in MODULOS for m in manutencao):
        raise ValueError('Módulo em manutenção desconhecido.')
    rede = {m: [] for m in MODULOS if m not in manutencao}
    for a, b, peso in conexoes:
        if (a not in MODULOS or b not in MODULOS or a == b
                or not math.isfinite(peso) or peso <= 0):
            raise ValueError('Conexão inválida.')
        if a not in rede or b not in rede or (a, b) in falhas or (b, a) in falhas:
            continue
        if any(v == b for v, _ in rede[a]):
            raise ValueError('Conexão duplicada.')
        rede[a].append((b, peso))
        rede[b].append((a, peso))
    return rede


def matriz_adjacencia(rede):
    """Matriz ponderada: zero na diagonal e ausência de arestas."""
    ordem = list(rede)
    matriz = [[0 for _ in ordem] for _ in ordem]
    for i, a in enumerate(ordem):
        for b, peso in rede[a]:
            matriz[i][ordem.index(b)] = peso
    return ordem, matriz


def bfs(rede, inicio):
    """Busca em largura com fila e índice: encontra níveis por número de saltos."""
    if inicio not in rede:
        return [], {}
    fila, pais = [inicio], {inicio: None}
    i = 0
    while i < len(fila):
        atual = fila[i]
        i += 1
        for vizinho, _ in rede[atual]:
            if vizinho not in pais:
                pais[vizinho] = atual
                fila.append(vizinho)
    return fila, pais


def dfs(rede, inicio):
    """Busca em profundidade com pilha; útil para analisar conectividade."""
    if inicio not in rede:
        return []
    pilha, visitados, ordem = [inicio], {}, []
    while pilha:
        atual = pilha.pop()
        if atual in visitados:
            continue
        visitados[atual] = True
        ordem.append(atual)
        for vizinho, _ in reversed(rede[atual]):
            if vizinho not in visitados:
                pilha.append(vizinho)
    return ordem


def reconstruir(pais, destino):
    if destino not in pais:
        return []
    caminho = []
    while destino is not None:
        caminho.append(destino)
        destino = pais[destino]
    return caminho[::-1]


def dijkstra(rede, inicio, destino):
    """Menor distância com pesos positivos; seleção linear, sem bibliotecas de grafos."""
    if inicio not in rede or destino not in rede:
        return [], math.inf
    distancias = {m: math.inf for m in rede}
    distancias[inicio] = 0
    pais = {inicio: None}
    pendentes = list(rede)
    while pendentes:
        atual = min(pendentes, key=lambda m: distancias[m])
        if distancias[atual] == math.inf:
            break
        pendentes.remove(atual)
        if atual == destino:
            return reconstruir(pais, destino), distancias[destino]
        for vizinho, peso in rede[atual]:
            alternativa = distancias[atual] + peso
            if vizinho in pendentes and alternativa < distancias[vizinho]:
                distancias[vizinho] = alternativa
                pais[vizinho] = atual
    return [], math.inf


def distancia_caminho(rede, caminho):
    if not caminho:
        return math.inf
    return sum(dict(rede[a])[b] for a, b in zip(caminho, caminho[1:]))


def componentes(rede):
    restantes = list(rede)
    grupos = []
    while restantes:
        grupo = dfs(rede, restantes[0])
        grupos.append(grupo)
        restantes = [m for m in restantes if m not in grupo]
    return grupos


def criticidade(rede):
    """Remove uma aresta/vértice por vez; compara quantidade de componentes."""
    base = len(componentes(rede))
    pontes, articulacoes = [], []
    for a in rede:
        for b, _ in rede[a]:
            if a >= b:
                continue
            teste = {m: [(v, p) for v, p in rede[m]
                         if not ((m == a and v == b) or (m == b and v == a))]
                     for m in rede}
            if len(componentes(teste)) > base:
                pontes.append((a, b))
    for alvo in rede:
        teste = {m: [(v, p) for v, p in rede[m] if v != alvo]
                 for m in rede if m != alvo}
        if len(componentes(teste)) > base:
            articulacoes.append(alvo)
    return pontes, articulacoes


def perda(distancia, energia):
    """L(d,q) = K*d*q², energia útil q em kWh e distância d em m."""
    if not all(math.isfinite(v) and v >= 0 for v in (distancia, energia)):
        raise ValueError('Distância e energia devem ser finitas e não negativas.')
    return K * distancia * energia ** 2


def derivada_perda(distancia, energia):
    perda(distancia, energia)  # valida os parâmetros
    return 2 * K * distancia * energia


def energia_possivel(distancia, disponivel):
    """Resolve q + K*d*q² = disponível pela raiz positiva, sem bibliotecas externas."""
    if not all(math.isfinite(v) and v >= 0 for v in (distancia, disponivel)):
        raise ValueError('Parâmetros energéticos inválidos.')
    return 2 * disponivel / (1 + math.sqrt(1 + 4 * K * distancia * disponivel))


def simular(geracao, reserva, falhas=(), manutencao=()):
    """Distribui por prioridade e rota mínima, conserva energia e informa déficits.
    Despacho por prioridade é uma heurística, não uma otimização global de cargas.
    """
    capacidade = MODULOS[ORIGEM][4]
    if not math.isfinite(geracao) or geracao < 0 or not 0 <= reserva <= capacidade:
        raise ValueError('Geração/reserva fora dos limites.')
    rede = criar_rede(falhas=falhas, manutencao=manutencao)
    # A geração e a bateria são injetadas pelo barramento ENE.
    disponivel = geracao + reserva if ORIGEM in rede else 0
    registros = []
    for m in sorted(MODULOS, key=lambda v: MODULOS[v][3]):
        if m == ORIGEM:
            continue
        demanda, prioridade = MODULOS[m][2:4]
        rota, d = dijkstra(rede, ORIGEM, m)
        if m not in rede:
            q, l, status = 0, 0, 'manutenção'
        elif not rota:
            q, l, status = 0, 0, 'alerta: isolado'
        else:
            # Cargas P2/P3 só usam energia acima da reserva protegida.
            # P1 pode usar toda a bateria; empate segue a ordem do cadastro.
            orcamento = disponivel if prioridade == 1 else max(0, disponivel - RESERVA_PROTEGIDA)
            if prioridade > 1 and any(r['prioridade'] == 1 and r['demanda'] - r['entregue'] > EPS
                                      for r in registros):
                orcamento = 0
            q = min(demanda, energia_possivel(d, orcamento))
            l = perda(d, q)
            disponivel = max(0, disponivel - q - l)
            status = 'ativo' if demanda - q < EPS else ('alerta: parcial' if q > EPS else 'alerta: sem energia')
        registros.append({'id': m, 'prioridade': prioridade, 'demanda': demanda,
                          'entregue': q, 'perda': l, 'rota': rota, 'distancia': d, 'status': status})
    util = sum(r['entregue'] for r in registros)
    perdas = sum(r['perda'] for r in registros)
    usado = util + perdas
    # A energia gerada é usada antes da bateria; sobra recarrega até a capacidade.
    descarga = max(0, usado - geracao)
    carga = min(capacidade - reserva, max(0, geracao - usado)) if ORIGEM in rede else 0
    final = reserva - descarga + carga
    excedente = max(0, geracao - usado - carga)
    demanda_total = sum(r['demanda'] for r in registros)
    deficit_critico = sum(r['demanda'] - r['entregue'] for r in registros if r['prioridade'] == 1)
    return {'registros': registros, 'geracao': geracao, 'reserva': reserva,
            'reserva_final': final, 'carga': carga, 'descarga': descarga,
            'excedente': excedente, 'demanda': demanda_total, 'util': util,
            'perdas': perdas, 'deficit': demanda_total - util,
            'deficit_critico': deficit_critico, 'eficiencia': 100 * util / usado if usado else 0,
            'alcance': len(bfs(rede, ORIGEM)[0]), 'rede': rede}


def comparar_rotas(destino='MED', energia=None, rede=None):
    if rede is None:
        rede = criar_rede()
    if destino not in MODULOS or destino == ORIGEM:
        raise ValueError('Selecione um módulo consumidor.')
    if energia is None:
        energia = MODULOS[destino][2]
    _, pais = bfs(rede, ORIGEM)
    rota_bfs = reconstruir(pais, destino)
    rota_min, d_min = dijkstra(rede, ORIGEM, destino)
    if not rota_min:
        return None
    d_bfs = distancia_caminho(rede, rota_bfs)
    l_bfs, l_min = perda(d_bfs, energia), perda(d_min, energia)
    return {'bfs': rota_bfs, 'dijkstra': rota_min, 'd_bfs': d_bfs, 'd_min': d_min,
            'l_bfs': l_bfs, 'l_min': l_min, 'economia': l_bfs - l_min,
            'percentual': 100 * (l_bfs - l_min) / l_bfs if l_bfs else 0,
            'energia': energia, 'derivada': derivada_perda(d_min, energia)}


def mostrar_modulos():
    for m, (nome, origem, consumo, prioridade, cap, unidade, intervalo, status) in MODULOS.items():
        print(f'{m} | {nome} | {origem} | {consumo} kWh | P{prioridade} | '
              f'{cap} {unidade} | comunicação a cada {intervalo} min | {status}')


def mostrar_rede(rede):
    print('Rede não direcionada | pesos em metros | lista de adjacência')
    for m, vizinhos in rede.items():
        print(f'{m}: ' + (', '.join(f'{v} ({p} m)' for v, p in vizinhos) or 'sem conexão'))
    print(f'{len(rede)} módulos, {sum(len(v) for v in rede.values()) // 2} conexões.')
    print('Mapa visual: rede_colonia.pdf (mesmas conexões).')


def mostrar_matriz(rede):
    ordem, matriz = matriz_adjacencia(rede)
    print('     ' + ' '.join(f'{m:>4}' for m in ordem))
    for m, linha in zip(ordem, matriz):
        print(f'{m:>4} ' + ' '.join(f'{p:>4}' for p in linha))
    print('0 = ausência de conexão direta ou diagonal; pesos em metros.')


def mostrar_rotas(destino):
    resultado = comparar_rotas(destino)
    if resultado is None:
        print('Módulo inacessível.')
        return
    r = resultado
    print(f"Energia útil: {r['energia']:.2f} kWh")
    print(f"BFS (menos saltos): {' -> '.join(r['bfs'])} | {r['d_bfs']} m | perda {r['l_bfs']:.4f} kWh")
    print(f"Dijkstra (menor distância): {' -> '.join(r['dijkstra'])} | {r['d_min']} m | perda {r['l_min']:.4f} kWh")
    print(f"Economia de perda: {r['economia']:.4f} kWh ({r['percentual']:.2f}%)")
    print(f"Derivada da perda em relação à energia útil: {r['derivada']:.4f} kWh/kWh")


def mostrar_criticidade(rede):
    pontes, articulacoes = criticidade(rede)
    print('Conexões críticas (pontes): ' + (', '.join(f'{a}-{b}' for a, b in pontes) or 'nenhuma'))
    print('Módulos de articulação: ' + (', '.join(articulacoes) or 'nenhum'))
    print('Fonte ENE: ponto funcional crítico e barramento único de energia.')
    print('Componentes:', len(componentes(rede)))


def mostrar_simulacao(nome):
    r = simular(*CENARIOS[nome])
    print(f'\nCENÁRIO: {nome.upper()} | intervalo de 1 h')
    print('Conexões indisponíveis:', CENARIOS[nome][2] or 'nenhuma')
    print('Módulos em manutenção:', CENARIOS[nome][3] or 'nenhum')
    for item in r['registros']:
        rota = ' -> '.join(item['rota']) or 'indisponível'
        print(f"{item['id']} P{item['prioridade']} | {item['entregue']:.2f}/{item['demanda']:.2f} kWh | "
              f"perda {item['perda']:.3f} | {item['status']} | {rota}")
    print(f"Geração: {r['geracao']:.2f} kWh | Bateria: {r['reserva']:.2f} -> {r['reserva_final']:.2f} kWh")
    print(f"Recarga: {r['carga']:.2f} | Descarga: {r['descarga']:.2f} | Excedente: {r['excedente']:.2f} kWh")
    print(f"Entrega: {r['util']:.2f}/{r['demanda']:.2f} | Perdas: {r['perdas']:.2f} | Déficit: {r['deficit']:.2f} kWh")
    print(f"Eficiência de transmissão: {r['eficiencia']:.2f}% | Alcance: {r['alcance']}/{len(MODULOS)} módulos")
    print('ALERTA CRÍTICO: demanda vital não atendida.' if r['deficit_critico'] > EPS
          else 'Demandas de prioridade 1 atendidas no modelo.')
    return r


def mostrar_resumo():
    print(f"{'Cenário':<18} {'Útil':>7} {'Perdas':>7} {'Déficit':>8} {'Bat.final':>10} {'Ef.%':>7}")
    for nome, parametros in CENARIOS.items():
        r = simular(*parametros)
        print(f"{nome:<18} {r['util']:7.2f} {r['perdas']:7.2f} {r['deficit']:8.2f} {r['reserva_final']:10.2f} {r['eficiencia']:7.2f}")
    print('Energia em kWh; eficiência mede energia útil / energia enviada, não atendimento da demanda.')


def demonstracao():
    rede = criar_rede()
    mostrar_modulos()
    mostrar_rede(rede)
    print('BFS:', ' -> '.join(bfs(rede, ORIGEM)[0]))
    print('DFS:', ' -> '.join(dfs(rede, ORIGEM)))
    mostrar_rotas('MED')
    mostrar_criticidade(rede)
    mostrar_resumo()
    mostrar_simulacao('falha_rota')
    mostrar_simulacao('alerta_critico')


def main():
    rede = criar_rede()
    while True:
        print('\n=== AURORA SIGER | SIGIC ===\n1. Consultar módulos\n2. Visualizar rede\n'
              '3. Caminhos mínimos e otimização\n4. BFS e DFS\n5. Conexões críticas\n'
              '6. Simular cenário\n7. Comparar cenários\n8. Matriz de adjacência\n0. Sair')
        try:
            opcao = input('Escolha: ').strip()
            if opcao == '0':
                print('Sistema encerrado.'); break
            elif opcao == '1':
                mostrar_modulos()
            elif opcao == '2':
                mostrar_rede(rede)
            elif opcao == '3':
                print('Destinos:', ', '.join(m for m in MODULOS if m != ORIGEM))
                destino = input('Código do módulo: ').strip().upper()
                mostrar_rotas(destino)
            elif opcao == '4':
                inicio = input('Módulo inicial (ex.: ENE): ').strip().upper()
                if inicio not in rede:
                    print('Módulo inexistente.'); continue
                print('BFS:', ' -> '.join(bfs(rede, inicio)[0]))
                print('DFS:', ' -> '.join(dfs(rede, inicio)))
            elif opcao == '5':
                mostrar_criticidade(rede)
            elif opcao == '6':
                nomes = list(CENARIOS)
                for i, nome in enumerate(nomes, 1):
                    print(f'{i}. {nome}')
                escolha = int(input('Número do cenário: '))
                if not 1 <= escolha <= len(nomes):
                    raise ValueError('Cenário inexistente.')
                mostrar_simulacao(nomes[escolha - 1])
            elif opcao == '7':
                mostrar_resumo()
            elif opcao == '8':
                mostrar_matriz(rede)
            else:
                print('Opção inválida. Tente novamente.')
        except ValueError as erro:
            print(f'Entrada inválida: {erro}')
        except (EOFError, KeyboardInterrupt):
            print('\nSistema encerrado.'); break


if __name__ == '__main__':
    if len(sys.argv) == 1:
        main()
    elif sys.argv[1:] == ['--demo']:
        demonstracao()
    else:
        print('Uso: python codigo_fonte.py [--demo]')
        sys.exit(2)
