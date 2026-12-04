"""Testes do SIGIC. Executar: python -m unittest discover -s arquivos_auxiliares -v."""
import math
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))
import codigo_fonte as s


class TestRede(unittest.TestCase):
    def setUp(self):
        self.rede = s.criar_rede()

    def test_dimensoes(self):
        self.assertEqual(len(self.rede), 8)
        self.assertEqual(sum(map(len, self.rede.values())), 24)

    def test_simetria(self):
        for a, vizinhos in self.rede.items():
            for b, p in vizinhos:
                self.assertIn((a, p), self.rede[b])

    def test_matriz(self):
        ordem, matriz = s.matriz_adjacencia(self.rede)
        self.assertEqual(len(matriz), 8)
        for i, a in enumerate(ordem):
            for j, b in enumerate(ordem):
                self.assertEqual(matriz[i][j], dict(self.rede[a]).get(b, 0))
                self.assertEqual(matriz[i][j], matriz[j][i])

    def test_bfs(self):
        ordem, pais = s.bfs(self.rede, 'ENE')
        self.assertEqual(len(set(ordem)), 8)
        self.assertEqual(s.reconstruir(pais, 'MED'), ['ENE', 'MED'])

    def test_dfs(self):
        ordem = s.dfs(self.rede, 'ENE')
        self.assertEqual(ordem[0], 'ENE')
        self.assertEqual(len(ordem), 8)
        self.assertEqual(set(ordem), set(self.rede))

    def test_dijkstra_medico(self):
        self.assertEqual(s.dijkstra(self.rede, 'ENE', 'MED'), (['ENE', 'CTR', 'MED'], 140))

    def test_dijkstra_mesmo_vertice(self):
        self.assertEqual(s.dijkstra(self.rede, 'ENE', 'ENE'), (['ENE'], 0))

    def test_dijkstra_falha(self):
        rede = s.criar_rede(falhas=[('MED', 'CTR')])
        self.assertEqual(s.dijkstra(rede, 'ENE', 'MED'), (['ENE', 'MED'], 160))

    def test_dijkstra_isolamento(self):
        rede = s.criar_rede(falhas=[('COM', 'LAB')])
        self.assertEqual(s.dijkstra(rede, 'ENE', 'LAB'), ([], math.inf))
        self.assertEqual(len(s.bfs(rede, 'ENE')[0]), 7)
        self.assertEqual(len(s.componentes(rede)), 2)

    def test_dijkstra_todos_pares(self):
        # Oráculo independente: enumera caminhos simples (rede pequena de 8 nós).
        def caminhos(a, b, vistos):
            if a == b:
                return [0]
            return [p + custo for v, p in self.rede[a] if v not in vistos
                    for custo in caminhos(v, b, vistos + [v])]
        for a in self.rede:
            for b in self.rede:
                rota, custo = s.dijkstra(self.rede, a, b)
                self.assertEqual(custo, min(caminhos(a, b, [a])))
                self.assertEqual(s.distancia_caminho(self.rede, rota), custo)

    def test_criticidade(self):
        pontes, articulacoes = s.criticidade(self.rede)
        self.assertEqual(pontes, [('COM', 'LAB')])
        self.assertEqual(set(articulacoes), {'ENE', 'COM'})

    def test_rede_independente(self):
        s.criar_rede(falhas=[('COM', 'LAB')])
        self.assertIn(('LAB', 65), s.criar_rede()['COM'])

    def test_manutencao(self):
        rede = s.criar_rede(manutencao=['AGR'])
        self.assertNotIn('AGR', rede)
        self.assertTrue(all('AGR' not in dict(v) for v in rede.values()))

    def test_peso_invalido(self):
        for p in (0, -1, math.inf, math.nan):
            with self.subTest(p=p), self.assertRaises(ValueError):
                s.criar_rede([('ENE', 'MED', p)])

    def test_conexao_duplicada(self):
        with self.assertRaises(ValueError):
            s.criar_rede([('ENE', 'MED', 1), ('MED', 'ENE', 2)])

    def test_vertice_invalido(self):
        self.assertEqual(s.bfs(self.rede, 'XYZ'), ([], {}))
        self.assertEqual(s.dfs(self.rede, 'XYZ'), [])
        self.assertEqual(s.dijkstra(self.rede, 'ENE', 'XYZ'), ([], math.inf))


class TestEnergia(unittest.TestCase):
    def test_perda(self):
        self.assertAlmostEqual(s.perda(140, 6), .1008)
        self.assertEqual(s.perda(140, 0), 0)

    def test_derivada(self):
        h = .00001
        numerica = (s.perda(140, 6+h) - s.perda(140, 6-h))/(2*h)
        self.assertAlmostEqual(s.derivada_perda(140, 6), numerica, places=7)

    def test_inversao(self):
        for d in (0, 80, 140, 300):
            for b in (0, 1, 15, 100):
                q = s.energia_possivel(d, b)
                self.assertAlmostEqual(q + s.perda(d, q), b)

    def test_otimizacao(self):
        r = s.comparar_rotas()
        self.assertAlmostEqual(r['economia'], .0144)
        self.assertAlmostEqual(r['percentual'], 12.5)
        self.assertIsNone(s.comparar_rotas('LAB', rede=s.criar_rede(falhas=[('COM', 'LAB')])))

    def test_conservacao_todos_cenarios(self):
        for nome, parametros in s.CENARIOS.items():
            with self.subTest(nome=nome):
                r = s.simular(*parametros)
                self.assertAlmostEqual(r['geracao'] + r['reserva'], r['util'] + r['perdas'] + r['reserva_final'] + r['excedente'])
                self.assertAlmostEqual(r['demanda'], r['util'] + r['deficit'])
                self.assertTrue(-s.EPS <= r['reserva_final'] <= 100+s.EPS)
                self.assertTrue(0 <= r['eficiencia'] <= 100)
                for item in r['registros']:
                    self.assertTrue(0 <= item['entregue'] <= item['demanda'])

    def test_nominal(self):
        r = s.simular(*s.CENARIOS['nominal'])
        self.assertAlmostEqual(r['util'], 74)
        self.assertAlmostEqual(r['deficit'], 0)
        self.assertGreater(r['reserva_final'], 60)

    def test_economia_reserva(self):
        r = s.simular(*s.CENARIOS['economia'])
        self.assertAlmostEqual(r['reserva_final'], 25)
        self.assertAlmostEqual(r['deficit_critico'], 0)
        self.assertGreater(r['deficit'], 0)

    def test_critico_sem_carga_secundaria(self):
        for nome in ('contingencia', 'alerta_critico'):
            r = s.simular(*s.CENARIOS[nome])
            self.assertGreater(r['deficit_critico'], 0)
            self.assertAlmostEqual(r['reserva_final'], 0)
            self.assertTrue(all(x['entregue'] == 0 for x in r['registros'] if x['prioridade'] > 1))

    def test_excedente(self):
        r = s.simular(*s.CENARIOS['excedente'])
        self.assertAlmostEqual(r['reserva_final'], 100)
        self.assertGreater(r['excedente'], 0)

    def test_isolamento(self):
        r = s.simular(*s.CENARIOS['isolamento'])
        lab = next(x for x in r['registros'] if x['id'] == 'LAB')
        self.assertEqual(lab['entregue'], 0)
        self.assertEqual(lab['status'], 'alerta: isolado')
        self.assertEqual(r['alcance'], 7)
        self.assertAlmostEqual(r['deficit'], 8)

    def test_manutencao(self):
        r = s.simular(*s.CENARIOS['manutencao'])
        agr = next(x for x in r['registros'] if x['id'] == 'AGR')
        self.assertEqual(agr['status'], 'manutenção')
        self.assertEqual(agr['entregue'], 0)

    def test_falha_rota(self):
        r = s.simular(*s.CENARIOS['falha_rota'])
        med = next(x for x in r['registros'] if x['id'] == 'MED')
        self.assertEqual(med['rota'], ['ENE', 'MED'])
        self.assertEqual(med['entregue'], 6)

    def test_sem_energia(self):
        r = s.simular(0, 0)
        self.assertEqual(r['util'], 0)
        self.assertEqual(r['eficiencia'], 0)
        self.assertEqual(r['deficit'], 74)

    def test_fonte_indisponivel(self):
        r = s.simular(20, 50, manutencao=['ENE'])
        self.assertEqual(r['util'], 0)
        self.assertEqual(r['reserva_final'], 50)
        self.assertEqual(r['excedente'], 20)
        self.assertEqual(r['alcance'], 0)

    def test_entradas_invalidas(self):
        for g, b in [(-1, 0), (0, -1), (0, 101), (math.inf, 0), (0, math.nan)]:
            with self.subTest(g=g, b=b), self.assertRaises(ValueError):
                s.simular(g, b)
        with self.assertRaises(ValueError):
            s.perda(-1, 1)

    def test_repetibilidade(self):
        a = s.simular(*s.CENARIOS['nominal'])
        s.simular(*s.CENARIOS['isolamento'])
        self.assertEqual(a, s.simular(*s.CENARIOS['nominal']))


class TestTerminal(unittest.TestCase):
    def executar(self, args, entrada=''):
        # Bytes UTF-8 explícitos para evitar dependência da página de código do Windows.
        import os
        env = dict(os.environ, PYTHONIOENCODING='utf-8')
        return subprocess.run([sys.executable, str(RAIZ/'codigo_fonte.py'), *args],
                              input=entrada, encoding='utf-8', capture_output=True,
                              cwd=RAIZ.parent, env=env, timeout=10)

    def test_menu_todas_opcoes(self):
        r = self.executar([], '1\n2\n3\nMED\n4\nENE\n5\n6\n6\n7\n8\n0\n')
        self.assertEqual(r.returncode, 0, r.stderr)
        for termo in ('Habitação', '140 m', 'BFS:', 'DFS:', 'COM-LAB', 'FALHA_ROTA', 'nominal', 'ausência de conexão', 'Sistema encerrado'):
            self.assertIn(termo, r.stdout)

    def test_menu_entradas_invalidas(self):
        r = self.executar([], 'x\n3\nXXX\n4\nXXX\n6\nabc\n6\n0\n0\n')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('Opção inválida', r.stdout)
        self.assertIn('Entrada inválida', r.stdout)
        self.assertIn('Módulo inexistente', r.stdout)

    def test_demo(self):
        r = self.executar(['--demo'])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('ALERTA CRÍTICO', r.stdout)
        self.assertIn('12.50%', r.stdout)

    def test_eof(self):
        self.assertEqual(self.executar([]).returncode, 0)


if __name__ == '__main__':
    unittest.main()
