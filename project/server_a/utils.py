import os
import pickle
import requests
import networkx as nx

def load_trechos(filename):
    if os.path.exists(filename):
        with open(filename, 'rb') as f:
            return pickle.load(f)
    return []

def save_trechos(filename, trechos):
    with open(filename, 'wb') as f:
        pickle.dump(trechos, f)

def fetch_trechos_from_servers(servers):
    all_trechos = []
    for server_url in servers:
        try:
            response = requests.get(f"{server_url}/return_trechos")
            print(f"Dados recebidos de {server_url}: {response.status_code}")
            all_trechos.extend(response.json())
        except requests.exceptions.RequestException as e:
            print(f"Erro ao acessar o servidor {server_url}: {e}")
    return all_trechos

def create_graph(trechos):
    grafo = nx.DiGraph()
    for trecho in trechos:
        if trecho["quantidade_passagens"] > 0:
            grafo.add_edge(
                trecho["origem"],
                trecho["destino"],
                id=trecho["id"],
                distancia=trecho["distancia"],
                passagens=trecho["quantidade_passagens"],
                servidor=trecho["servidor"]
            )
    return grafo


def create_routes(grafo, origem, destino):
    rotas = []
    rotas_unicas = set()
    try:
        all_paths = list(nx.all_simple_paths(grafo, source=origem, target=destino))

        for path in all_paths:
            trechos_rota = get_trechos_da_rota(grafo, path)
            rota_str = " -> ".join([f"{trecho['origem']}->{trecho['destino']}" for trecho in trechos_rota])
            if rota_str not in rotas_unicas:
                rotas_unicas.add(rota_str)
                rotas.append((trechos_rota, sum(trecho['distancia'] for trecho in trechos_rota)))

        rotas = [rota[0] for rota in sorted(rotas, key=lambda x: x[1])[:10]]
    except nx.NetworkXNoPath:
        print("Nenhum caminho encontrado.")
    return rotas

def get_trechos_da_rota(grafo, rota):
    return [
        {
            "id": grafo[rota[i]][rota[i + 1]]["id"],
            "servidor": grafo[rota[i]][rota[i + 1]]["servidor"],
            "origem": rota[i],
            "destino": rota[i + 1],
            "distancia": grafo[rota[i]][rota[i + 1]]["distancia"],
            "quantidade_passagens": grafo[rota[i]][rota[i + 1]]["passagens"]
        }
        for i in range(len(rota) - 1)
    ]
