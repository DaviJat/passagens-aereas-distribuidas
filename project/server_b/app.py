import os
import threading
from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from utils import create_routes, fetch_trechos_from_servers, load_trechos, save_trechos, create_graph

# Inicialização do aplicativo Flask e configuração de CORS
app = Flask(__name__)
CORS(app)

# Configurações do servidor
server_id = "b"  # Mude este valor para "a", "b", ou "c" conforme o servidor
servers = {
    "a": "http://127.0.0.1:5000",
    "b": "http://127.0.0.1:5001",
    "c": "http://127.0.0.1:5002"
}

# Caminho do arquivo de dados
filename = os.path.join("project", f"server_{server_id}", f"trechos_server_{server_id}.plk")

# Garante que apenas uma requisição por vez leia e altere o arquivo de trechos
trechos_lock = threading.Lock()

def reservar_local(itens):
    """Reserva uma passagem em cada trecho deste servidor. Reserva todos ou nenhum."""
    with trechos_lock:
        trechos = {t["id"]: t for t in load_trechos(filename)}
        for item in itens:
            trecho = trechos.get(item["id"])
            if trecho is None or trecho["quantidade_passagens"] < 1:
                return False
            trecho["quantidade_passagens"] -= 1
        save_trechos(filename, list(trechos.values()))
    return True

def cancelar_local(itens):
    """Devolve as passagens reservadas neste servidor."""
    with trechos_lock:
        trechos = {t["id"]: t for t in load_trechos(filename)}
        for item in itens:
            if item["id"] in trechos:
                trechos[item["id"]]["quantidade_passagens"] += 1
        save_trechos(filename, list(trechos.values()))

def reservar(servidor, itens):
    """Reserva os trechos no servidor da companhia responsável."""
    if servidor == server_id:
        return reservar_local(itens)
    response = requests.post(f"{servers[servidor]}/reservar", json={"trechos": itens}, timeout=5)
    return response.status_code == 200

def cancelar(servidor, itens):
    """Cancela a reserva no servidor da companhia responsável."""
    if servidor == server_id:
        cancelar_local(itens)
    else:
        requests.post(f"{servers[servidor]}/cancelar", json={"trechos": itens}, timeout=5)

@app.route('/trechos', methods=['GET'])
def get_trechos():
    origem = request.args.get('origem', '')
    destino = request.args.get('destino', '')
    all_trechos = fetch_trechos_from_servers(servers.values())
    trechos_in_graph = create_graph(all_trechos)
    all_routes = create_routes(trechos_in_graph, origem, destino)

    return jsonify(all_routes), 200

@app.route('/return_trechos', methods=['GET'])
def return_trechos():
    with trechos_lock:
        trechos = load_trechos(filename)
    return jsonify(trechos), 200

@app.route('/comprar', methods=['POST'])
def comprar():
    """Compra uma rota completa, mesmo com trechos de companhias diferentes."""
    data = request.get_json()
    print(f"Recebido pedido de compra: {data}")

    # Agrupa os trechos da rota por companhia
    por_servidor = {}
    for trecho in data.get("rota", []):
        por_servidor.setdefault(trecho["servidor"], []).append({"id": trecho["id"]})

    if not por_servidor or any(servidor not in servers for servidor in por_servidor):
        return jsonify({"status": "error", "message": "Rota inválida"}), 400

    reservados = []
    for servidor, itens in por_servidor.items():
        try:
            sucesso = reservar(servidor, itens)
        except requests.exceptions.RequestException as e:
            print(f"Erro de conexão com o servidor {servidor.upper()}: {e}")
            sucesso = False

        if not sucesso:
            # Desfaz as reservas já feitas, para que a compra seja completa ou não aconteça
            for outro, itens_reservados in reservados:
                try:
                    cancelar(outro, itens_reservados)
                except requests.exceptions.RequestException as e:
                    print(f"Erro ao cancelar a reserva no servidor {outro.upper()}: {e}")
            return jsonify({"status": "error", "message": "Trecho indisponível"}), 409

        reservados.append((servidor, itens))

    return jsonify({"status": "success", "message": "Compra realizada com sucesso"}), 200

@app.route('/reservar', methods=['POST'])
def receber_reserva():
    """Reserva pedida por outro servidor."""
    if reservar_local(request.get_json()["trechos"]):
        return jsonify({"status": "success"}), 200
    return jsonify({"status": "error", "message": "Trecho indisponível"}), 409

@app.route('/cancelar', methods=['POST'])
def receber_cancelamento():
    """Cancelamento pedido por outro servidor."""
    cancelar_local(request.get_json()["trechos"])
    return jsonify({"status": "success"}), 200

@app.route('/check_trecho_status', methods=['GET'])
def check_trecho_status():
    data = request.get_json()
    trecho_id = data.get("id")
    with trechos_lock:
        trechos = load_trechos(filename)

    for trecho in trechos:
        if trecho["id"] == trecho_id and trecho["quantidade_passagens"] > 0:
            return jsonify({"disponivel": True}), 200
    return jsonify({"disponivel": False}), 404

if __name__ == "__main__":
    app.run(port=5000 if server_id == "a" else 5001 if server_id == "b" else 5002)
