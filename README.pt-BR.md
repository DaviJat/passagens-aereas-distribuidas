# Venda Distribuída de Passagens Aéreas

Sistema em que três companhias aéreas compartilham seus trechos. Cada companhia tem o próprio servidor, e o cliente pode consultar rotas que combinam empresas diferentes.

Projeto da disciplina TEC 502 (MI - Concorrência e Conectividade), da Universidade Estadual de Feira de Santana (UEFS), desenvolvido em 2024 por Davi Jatobá Galdino e Gabriel Sena Barbosa.

## Funcionalidades

- Três servidores independentes, que se comunicam por uma API REST.
- Busca das 10 menores rotas, reunindo os trechos de todos os servidores.
- Compra de rotas de uma mesma companhia, encaminhada ao servidor responsável.
- Bloqueio por trecho durante a compra.
- Interface web para buscar e comprar rotas.
- Teste com 500 clientes simulados.

A compra de rotas com mais de uma companhia não é concluída na versão final. O [relatório](docs/relatorio.md) descreve essa e outras limitações.

## Tecnologias

Python, Flask, NetworkX, HTML, CSS, JavaScript e Docker.

## API

| Método | Rota | O que faz |
| --- | --- | --- |
| `GET` | `/trechos?origem=&destino=` | Lista as rotas entre duas cidades |
| `GET` | `/return_trechos` | Retorna os trechos do próprio servidor |
| `POST` | `/comprar` | Compra os trechos de uma rota |
| `GET` | `/check_trecho_status` | Informa se um trecho está disponível |

## Como executar

Execute os comandos na raiz do projeto, pois os servidores usam caminhos relativos a ela.

```bash
pip install flask flask-cors requests networkx
python create_trechos.py
```

O segundo comando recria os trechos com 100 passagens cada. Depois, inicie cada servidor em um terminal:

```bash
python project/server_a/app.py   # http://127.0.0.1:5000
python project/server_b/app.py   # http://127.0.0.1:5001
python project/server_c/app.py   # http://127.0.0.1:5002
```

Para usar a interface, abra `project/client/index.html` no navegador.

### Teste de concorrência

Com os três servidores em execução:

```bash
python teste_exclusao_mutua.py
```

O teste mostra as compras concluídas, as recusadas e o total por trecho. Para repeti-lo com o estoque completo, encerre os servidores, execute `create_trechos.py` e inicie-os novamente.

## Estrutura

```text
.
├── project/
│   ├── client/                # Interface web
│   ├── server_a/              # Servidor da companhia A
│   ├── server_b/              # Servidor da companhia B
│   └── server_c/              # Servidor da companhia C
├── create_trechos.py          # Cria os trechos iniciais
├── print_rotas.py             # Mostra os trechos salvos
├── teste_exclusao_mutua.py    # Teste de concorrência
└── docs/                      # Relatório do projeto
```

O [relatório completo](docs/relatorio.md) descreve a metodologia, as decisões de projeto e os testes.
