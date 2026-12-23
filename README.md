# Distributed Airline Ticket Sales

**English** | [Português](README.pt-BR.md)

System in which three airlines share their flight legs. Each airline has its own server, and a client can buy, in a single purchase, a route that combines different airlines.

University project for the Concurrency and Connectivity course (TEC 502) at the State University of Feira de Santana (UEFS), Brazil, developed in 2024 by Davi Jatobá Galdino and Gabriel Sena Barbosa.

## Features

- Three independent servers that communicate through a REST API.
- Finds the 10 shortest routes, combining the legs from every server.
- All-or-nothing purchases across airlines: if one leg cannot be reserved, the other reservations are canceled.
- Locking during the purchase, so that simultaneous requests never sell more tickets than available.
- Web interface to search and buy routes.
- Tests for mixed routes, server failure and 150 simultaneous purchases.

## Tech stack

Python, Flask, NetworkX, HTML, CSS, JavaScript and Docker.

## How a purchase works

1. Any server can receive the request. It groups the legs by airline.
2. It asks each airline's server to reserve its legs. That server reads, checks and updates its tickets while holding a lock.
3. If every reservation succeeds, the purchase is complete. If one is refused or a server is down, the previous reservations are canceled.

## API

| Method | Route | Description |
| --- | --- | --- |
| `GET` | `/trechos?origem=&destino=` | List the routes between two cities |
| `GET` | `/return_trechos` | Return this server's own legs |
| `POST` | `/comprar` | Buy the legs of a route |
| `POST` | `/reservar` | Reserve legs for another server |
| `POST` | `/cancelar` | Cancel a reservation for another server |
| `GET` | `/check_trecho_status` | Check whether a leg is available |

## How to run

Run the commands from the project root, since the servers use paths relative to it.

```bash
pip install flask flask-cors requests networkx
python create_trechos.py
```

The second command recreates the legs with 100 tickets each. Then start each server in its own terminal:

```bash
python project/server_a/app.py   # http://127.0.0.1:5000
python project/server_b/app.py   # http://127.0.0.1:5001
python project/server_c/app.py   # http://127.0.0.1:5002
```

To use the interface, open `project/client/index.html` in the browser.

## Tests

The tests start their own servers in a temporary folder. Ports 5000, 5001 and 5002 must be free.

```bash
python -m unittest teste_compra -v
```

The `teste_exclusao_mutua.py` script simulates 500 clients and requires the three servers to be running. To repeat it with full stock, stop the servers, run `create_trechos.py` and start them again.

## Project structure

```text
.
├── project/
│   ├── client/                # Web interface
│   ├── server_a/              # Airline A server
│   ├── server_b/              # Airline B server
│   └── server_c/              # Airline C server
├── create_trechos.py          # Creates the initial legs
├── print_rotas.py             # Shows the saved legs
├── teste_compra.py            # Purchase tests
├── teste_exclusao_mutua.py    # Simulation with 500 clients
└── docs/                      # Project report
```

The [full report](docs/relatorio.md), in Portuguese, describes the methodology, the design decisions and the known limitations.
