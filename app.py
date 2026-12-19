
from flask import Flask, render_template, request, jsonify
import contextlib
import threading
import queue

app = Flask(__name__)
execs = {}

@app.route("/", methods=["GET"])
def inicio():
    return render_template(
        "index.html",
        nome="PyRun",
        versao="1.0"
    )

@app.route("/executar", methods=["POST"])
def executar():
    id = request.json.get("id")
    cod = request.json.get("codigo", "")

    fi = queue.Queue()
    sai = queue.Queue()

    execs[id] = {
        "fila": fi,
        "saida": sai,
        "esperando": False,
        "ativo": True
    }

    def ler(msg=""):
        if msg:
            sai.put(msg)

        execs[id]["esperando"] = True
        valor = fi.get()
        execs[id]["esperando"] = False

        return valor

    def rodar():
        try:
            with contextlib.redirect_stdout(tipo_saida(sai)):
                amb = {
                    "__builtins__": __builtins__,
                    "input": ler
                }

                exec(cod, amb)

        except:
            pass

        execs[id]["ativo"] = False
        sai.put("\n")

    threading.Thread(target=rodar, daemon=True).start()

    return jsonify({"ok": True})

class tipo_saida:
    def __init__(self, fila):
        self.fila = fila

    def write(self, texto):
        if texto:
            self.fila.put(texto)

    def flush(self):
        pass

@app.route("/entrada", methods=["POST"])
def entrada():
    id = request.json.get("id")
    valor = request.json.get("valor", "")

    if id in execs:
        execs[id]["fila"].put(valor)

    return jsonify({"ok": True})

@app.route("/saida", methods=["GET"])
def saida():
    id = request.args.get("id")

    if id not in execs:
        return jsonify({
            "texto": "",
            "esperando": False,
            "ativo": False
        })

    dados = execs[id]
    texto = ""

    while not dados["saida"].empty():
        texto += dados["saida"].get()

    return jsonify({
        "texto": texto,
        "esperando": dados["esperando"],
        "ativo": dados["ativo"]
    })

if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)

from flask import Flask, render_template, request, jsonify
import threading
import queue
import sys

app = Flask(__name__)
execs = {}

class Saida:
    def __init__(self, fila):
        self.fila = fila

    def write(self, texto):
        if texto:
            self.fila.put(texto)

    def flush(self):
        pass

@app.route("/")
def inicio():
    return render_template("index.html", nome="PyRun", versao="1.0")

@app.route("/executar", methods=["POST"])
def executar():
    id = request.json.get("id")
    cod = request.json.get("codigo", "")

    fi = queue.Queue()
    sai = queue.Queue()

    execs[id] = {
        "fila": fi,
        "saida": sai,
        "esperando": False,
        "ativo": True
    }

    def ler(msg=""):
        if msg:
            sai.put(msg)

        execs[id]["esperando"] = True
        valor = fi.get()
        execs[id]["esperando"] = False
        return valor

    def rodar():
        try:
            amb = {
                "__builtins__": __builtins__,
                "input": ler,
                "print": lambda *args, sep=" ", end="\n": sai.put(
                    sep.join(map(str, args)) + end
                )
            }

            exec(cod, amb)

        except Exception:
            pass

        finally:
            execs[id]["ativo"] = False

    threading.Thread(target=rodar, daemon=True).start()

    return jsonify({"ok": True})


@app.route("/entrada", methods=["POST"])
def entrada():
    id = request.json.get("id")
    valor = request.json.get("valor", "")

    if id in execs:
        execs[id]["fila"].put(valor)

    return jsonify({"ok": True})


@app.route("/saida")
def saida():
    id = request.args.get("id")

    if id not in execs:
        return jsonify({
            "texto": "",
            "esperando": False,
            "ativo": False
        })

    dados = execs[id]
    texto = ""

    while not dados["saida"].empty():
        texto += dados["saida"].get()

    return jsonify({
        "texto": texto,
        "esperando": dados["esperando"],
        "ativo": dados["ativo"]
    })


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
