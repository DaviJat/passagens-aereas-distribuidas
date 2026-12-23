# Venda Distribuída de Passagens Aéreas

**Português** | [English](README.en.md)

Sistema em que três companhias aéreas compartilham seus trechos. Cada companhia tem o próprio servidor, e o cliente pode comprar, de uma só vez, uma rota que combina empresas diferentes.

Projeto da disciplina TEC 502 (MI - Concorrência e Conectividade), da Universidade Estadual de Feira de Santana (UEFS), desenvolvido em 2024 por Davi Jatobá Galdino e Gabriel Sena Barbosa.

## Funcionalidades

- Três servidores independentes, que se comunicam por uma API REST.
- Busca das 10 menores rotas, reunindo os trechos de todos os servidores.
- Compra de rotas com uma ou mais companhias. Se um trecho não puder ser reservado, as outras reservas são canceladas.
- Bloqueio durante a compra, para que o limite de passagens seja respeitado em pedidos simultâneos.
- Interface web para buscar e comprar rotas.
- Testes de rotas mistas, falha de servidor e 150 compras no mesmo instante.

## Tecnologias

Python, Flask, NetworkX, HTML, CSS, JavaScript e Docker.

## API

| Método | Rota | O que faz |
| --- | --- | --- |
| `GET` | `/trechos?origem=&destino=` | Lista as rotas entre duas cidades |
| `GET` | `/return_trechos` | Retorna os trechos do próprio servidor |
| `POST` | `/comprar` | Compra os trechos de uma rota |
| `POST` | `/reservar` | Reserva trechos a pedido de outro servidor |
| `POST` | `/cancelar` | Cancela uma reserva a pedido de outro servidor |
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

## Testes

Os testes iniciam os próprios servidores em uma pasta temporária. As portas 5000, 5001 e 5002 precisam estar livres.

```bash
python -m unittest teste_compra -v
```

O script `teste_exclusao_mutua.py` simula 500 clientes e exige que os três servidores já estejam em execução. Para repeti-lo com o estoque completo, encerre os servidores, execute `create_trechos.py` e inicie-os novamente.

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
├── teste_compra.py            # Testes da compra
├── teste_exclusao_mutua.py    # Simulação com 500 clientes
└── docs/                      # Relatório do projeto
```

O [relatório completo](docs/relatorio.md) descreve a metodologia, as decisões de projeto e os testes.
