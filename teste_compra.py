"""Testes da compra de passagens: python -m unittest teste_compra -v

Inicia os três servidores em uma pasta temporária, sem alterar os trechos do projeto.
As portas 5000, 5001 e 5002 precisam estar livres.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor

import requests

RAIZ = os.path.dirname(os.path.abspath(__file__))
SERVIDORES = {"a": "http://127.0.0.1:5000", "b": "http://127.0.0.1:5001", "c": "http://127.0.0.1:5002"}


def passagens(servidor, trecho_id):
    trechos = requests.get(f"{SERVIDORES[servidor]}/return_trechos", timeout=5).json()
    return next(t["quantidade_passagens"] for t in trechos if t["id"] == trecho_id)


def comprar(*rota, via="a"):
    dados = {"rota": [{"servidor": servidor, "id": trecho_id} for servidor, trecho_id in rota]}
    return requests.post(f"{SERVIDORES[via]}/comprar", json=dados, timeout=60).status_code


def comprar_juntos(quantidade, rota):
    """Faz várias compras no mesmo instante, alternando o servidor que recebe o pedido."""
    largada = threading.Barrier(quantidade)

    def cliente(i):
        largada.wait()
        return comprar(*rota, via="abc"[i % 3])

    with ThreadPoolExecutor(quantidade) as executor:
        return list(executor.map(cliente, range(quantidade)))


class TesteCompra(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.pasta, ignore_errors=True)
        subprocess.run([sys.executable, os.path.join(RAIZ, "create_trechos.py")], cwd=self.pasta, check=True)
        self.processos = {}
        for servidor in SERVIDORES:
            processo = subprocess.Popen(
                [sys.executable, os.path.join(RAIZ, "project", f"server_{servidor}", "app.py")],
                cwd=self.pasta, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.processos[servidor] = processo
            self.addCleanup(self.encerrar, servidor)
        for servidor, url in SERVIDORES.items():
            self.esperar(servidor, url)

    def encerrar(self, servidor):
        self.processos[servidor].terminate()
        self.processos[servidor].wait()

    def esperar(self, servidor, url):
        for _ in range(100):
            if self.processos[servidor].poll() is not None:
                self.fail(f"O servidor {servidor} não iniciou. A porta está livre?")
            try:
                requests.get(f"{url}/return_trechos", timeout=1)
                return
            except requests.exceptions.RequestException:
                time.sleep(0.1)
        self.fail(f"O servidor {servidor} não respondeu.")

    def test_compra_rota_de_uma_companhia_em_qualquer_servidor(self):
        self.assertEqual(comprar(("b", 1), ("b", 9), via="a"), 200)
        self.assertEqual((passagens("b", 1), passagens("b", 9)), (99, 99))

    def test_compra_rota_com_companhias_diferentes(self):
        self.assertEqual(comprar(("a", 3), ("b", 9), ("c", 2)), 200)
        self.assertEqual((passagens("a", 3), passagens("b", 9), passagens("c", 2)), (99, 99, 99))

    def test_cancela_a_reserva_quando_um_trecho_esta_esgotado(self):
        for _ in range(100):
            self.assertEqual(comprar(("b", 9), via="b"), 200)
        self.assertEqual(comprar(("a", 3), ("b", 9)), 409)
        self.assertEqual((passagens("a", 3), passagens("b", 9)), (100, 0))

    def test_cancela_a_reserva_quando_um_servidor_esta_fora_do_ar(self):
        self.encerrar("b")
        self.assertEqual(comprar(("a", 3), ("b", 9)), 409)
        self.assertEqual(passagens("a", 3), 100)

    def test_rejeita_rota_invalida(self):
        self.assertEqual(comprar(), 400)
        self.assertEqual(comprar(("x", 1)), 400)

    def test_compras_simultaneas_nao_passam_do_limite(self):
        respostas = comprar_juntos(150, [("a", 5)])
        self.assertEqual((respostas.count(200), respostas.count(409)), (100, 50))
        self.assertEqual(passagens("a", 5), 0)

    def test_compras_simultaneas_de_rotas_mistas(self):
        respostas = comprar_juntos(150, [("a", 3), ("b", 9)])
        vendidas = respostas.count(200)
        self.assertLessEqual(vendidas, 100)
        self.assertEqual((passagens("a", 3), passagens("b", 9)), (100 - vendidas, 100 - vendidas))


if __name__ == "__main__":
    unittest.main()
