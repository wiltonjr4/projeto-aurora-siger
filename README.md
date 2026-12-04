# Missão Aurora Siger 🚀

**Projeto Integrador | Ciência da Computação | FIAP**

A **Missão Aurora Siger** é um projeto acadêmico desenvolvido em fases, com simulações computacionais relacionadas à exploração espacial e à preparação de uma base humana em Marte.

Seu objetivo é aplicar, em cenários de estudo, conceitos de programação, algoritmos, estruturas de dados e raciocínio lógico. **Não se trata de software aeroespacial real:** dados, parâmetros e condições operacionais são fictícios.

## Fases do projeto

### Fase 1 | Verificação pré-decolagem

**Status: concluída.**

Simulação de parâmetros de telemetria e de condições pré-decolagem, com regras para avaliação de segurança, identificação de falhas e estimativas energéticas.

- **Tecnologias:** Python; Google Colab/Jupyter Notebook.
- **Conceitos:** condicionais, funções, análise de parâmetros e organização de dados.
- **Acesse:** [Fase 1](fase_01_pre_decolagem/)

### Fase 2 | MGPEB: Gerenciamento de Pouso e Estabilização de Base

**Status: concluída, com casos de teste no repositório.**

Protótipo de uma rotina de análise de pouso de **sete módulos simulados** destinados à implantação de uma base em Marte. A aplicação organiza a fila operacional e classifica os módulos entre situações como pousado, em espera ou em alerta, com base em regras explícitas.

Implementações centrais:

- **Listas, dicionários e fila:** representação dos módulos e controle da sequência de análise.
- **Busca linear:** consulta por ID e identificação de informações como menor percentual de combustível.
- **Bubble Sort:** ordenação dos módulos conforme prioridade, sem modificar a lista de entrada.
- **Lógica booleana e transição de estados:** análise de sensores, combustível, chegada e condições de pouso.
- **Testes com `assert`:** cenários de busca, ordenação, filas e condições operacionais simuladas.

- **Tecnologias:** Python, biblioteca padrão.
- **Acesse:** [Documentação e código da Fase 2](fase_02_mgpeb/)

### Fase 3 | SIGIC: Sistema Integrado de Gestão Inteligente da Colônia

**Status: concluída.**

Simula o monitoramento energético de uma colônia marciana após os pousos da Fase 2, integrando dados hierárquicos, regressão linear simples para estimativa de geração eólica, regras de decisão, prioridades de suporte à vida, balanço entre geração, consumo e bateria, além de 21 testes automatizados.

- **Tecnologias:** Python (biblioteca padrão), listas, dicionários, funções, condições e mínimos quadrados.
- **Acesse:** [Fase 3: documentação e código](fase_03_sistema_integrado_colonia/)
- **Execução:** entre na pasta da Fase 03 e rode `python main.py todos`.
- **Testes:** `python -m unittest discover -s tests -v`.

### Fase 4 | SIGIC: Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia

**Status: concluída.**

Etapa final do projeto integrador: representação de uma smart grid marciana com oito módulos e doze conexões ponderadas, análise de conectividade, otimização de rotas e distribuição energética por prioridades operacionais.

- **Algoritmos:** BFS, DFS, Dijkstra, identificação de pontes e vértices de articulação.
- **Estruturas:** listas, tuplas, dicionários, listas e matrizes de adjacência.
- **Modelagem:** função quadrática de perda energética, cálculo diferencial e balanço de energia.
- **Simulações:** oito cenários, incluindo falha de rota, isolamento e manutenção; critérios de sustentabilidade e governança ESG.
- **Validação:** 36 testes automatizados, incluindo comparação independente dos caminhos mínimos entre os 64 pares de módulos.
- **Tecnologias:** Python 3.8+ e biblioteca padrão, sem dependências externas.

[Acesse a Fase 4](fase_04_sigic/) · [Mapa da rede (PDF)](fase_04_sigic/rede_colonia.pdf) · [Documentação (PDF)](fase_04_sigic/documentacao_complementar.pdf) · [Vídeo de apresentação](https://youtu.be/iYnoxosaTF8)

```bash
cd fase_04_sigic
python codigo_fonte.py
python codigo_fonte.py --demo
python -m unittest discover -s arquivos_auxiliares -v
```

### Rodar a Fase 2

```bash
cd fase_02_mgpeb
python mgpeb.py
```

Para executar os testes disponibilizados:

```bash
python test_mgpeb.py
```

A Fase 2 não exige dependências de terceiros. Para informações completas sobre módulos, cenários, decisões e limites da simulação, consulte o [README da Fase 2](fase_02_mgpeb/README.md).

## Conhecimentos demonstrados

| Área | Aplicação no projeto |
| --- | --- |
| Programação | Funções, condições, laços e organização de módulos |
| Estruturas de dados | Listas, dicionários, filas e histórico de estados |
| Algoritmos | Busca linear, Bubble Sort, BFS, DFS e Dijkstra |
| Modelagem | Regras para representar estados e prioridades da operação simulada |
| Verificação | Casos de teste e validação de cenários |
| Gestão energética e previsão | Regressão linear, priorização de cargas e balanço de energia da Fase 3 |

| Grafos e otimização | Redes ponderadas, caminhos mínimos, conectividade e cálculo diferencial |
| Sustentabilidade e governança | Eficiência energética, priorização de sistemas críticos e critérios ESG |

## Autor

**Wilton Junior**  
Ciência da Computação, FIAP  
[GitHub](https://github.com/wiltonjr4) · [LinkedIn](https://www.linkedin.com/in/wilton-bezerra-27452820a/)

---

> **Aviso:** este repositório tem finalidade educacional. Não representa uma implementação certificada para uso espacial ou crítico.
