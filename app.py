from flask import Flask, request
import jwt
import datetime as dt
import secrets

app = Flask(__name__)

CHAVE_SECRETA = "123"

USUARIOS = {
    "ana": {"senha": "senha123", "papel": "cliente", "saldo": 2500},
    "bruno": {"senha": "banco2024", "papel": "cliente", "saldo": 800},
    "carla": {"senha": "gerente2024", "papel": "gerente", "saldo": 50000},
}

EVENTOS = []
CORRECAO_DONO_ATIVA = False


def registrar_evento(tipo, descricao):
    EVENTOS.append({
        "tipo": tipo,
        "descricao": descricao,
        "hora": dt.datetime.utcnow().strftime("%H:%M:%S"),
    })


@app.route("/")
def home():
    return "Bem-vindo ao Broken Bank."


@app.route("/status")
def status():
    return {"status": "online"}


@app.route("/mapa")
def mapa():
    return app.send_static_file("mapa.html")


@app.route("/eventos", methods=["GET"])
def listar_eventos():
    return {"eventos": EVENTOS}


@app.route("/log", methods=["POST"])
def receber_log():
    dados = request.get_json()
    registrar_evento(dados.get("tipo"), dados.get("descricao"))
    return {"ok": True}


@app.route("/login", methods=["POST"])
def login():
    dados = request.get_json()
    usuario = dados.get("usuario")
    senha = dados.get("senha")

    conta = USUARIOS.get(usuario)
    if not conta or conta["senha"] != senha:
        return {"erro": "usuário ou senha inválidos"}, 401

    token = jwt.encode(
        {
            "usuario": usuario,
            "papel": conta["papel"],
            "exp": dt.datetime.utcnow() + dt.timedelta(hours=1),
        },
        CHAVE_SECRETA,
        algorithm="HS256",
    )

    registrar_evento("login", f"{usuario} fez login como {conta['papel']}")

    return {"token": token}


def pegar_token_do_cabecalho():
    cabecalho = request.headers.get("Authorization", "")
    if cabecalho.startswith("Bearer "):
        return cabecalho.replace("Bearer ", "")
    return None


@app.route("/conta/<usuario_alvo>", methods=["GET"])
def extrato(usuario_alvo):
    token = pegar_token_do_cabecalho()
    if not token:
        return {"erro": "token não enviado"}, 401

    try:
        payload = jwt.decode(token, CHAVE_SECRETA, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return {"erro": "token expirado"}, 401
    except jwt.InvalidTokenError:
        return {"erro": "token inválido"}, 401

    if CORRECAO_DONO_ATIVA and payload.get("usuario") != usuario_alvo:
        return {"erro": "você só pode ver sua própria conta"}, 403

    conta = USUARIOS.get(usuario_alvo)
    if not conta:
        return {"erro": "conta não encontrada"}, 404

    return {"usuario": usuario_alvo, "saldo": conta["saldo"]}


@app.route("/vault", methods=["GET"])
def vault():
    token = pegar_token_do_cabecalho()
    if not token:
        return {"erro": "token não enviado"}, 401

    try:
        payload = jwt.decode(token, CHAVE_SECRETA, algorithms=["HS256"])
    except jwt.ExpiredSignatureError:
        return {"erro": "token expirado"}, 401
    except jwt.InvalidTokenError:
        return {"erro": "token inválido"}, 401

    if payload.get("papel") != "gerente":
        registrar_evento("acesso_negado", f"{payload.get('usuario')} tentou acessar o cofre sem permissão")
        return {"erro": "acesso negado"}, 403

    registrar_evento("cofre_acessado", f"{payload.get('usuario')} acessou o cofre")

    return {
        "mensagem": "Bem-vinda ao cofre.",
        "contas_totais": sum(c["saldo"] for c in USUARIOS.values()),
    }


@app.route("/reset", methods=["POST"])
def reset():
    global EVENTOS, CORRECAO_DONO_ATIVA, CHAVE_SECRETA
    EVENTOS = []
    CORRECAO_DONO_ATIVA = False
    CHAVE_SECRETA = "123"
    USUARIOS["ana"]["saldo"] = 2500
    USUARIOS["bruno"]["saldo"] = 800
    USUARIOS["carla"]["saldo"] = 50000
    return {"ok": True, "mensagem": "Estado reiniciado"}


@app.route("/corrigir/chave", methods=["POST"])
def corrigir_chave():
    global CHAVE_SECRETA
    CHAVE_SECRETA = secrets.token_hex(32)
    registrar_evento("correcao", "Chave de assinatura trocada por uma gerada aleatoriamente")
    return {"ok": True, "mensagem": "Chave corrigida"}


@app.route("/corrigir/dono", methods=["POST"])
def corrigir_dono():
    global CORRECAO_DONO_ATIVA
    CORRECAO_DONO_ATIVA = True
    registrar_evento("correcao", "Checagem de dono da conta ativada no extrato")
    return {"ok": True, "mensagem": "Correção aplicada"}


if __name__ == "__main__":
    app.run(debug=True, port=5000)