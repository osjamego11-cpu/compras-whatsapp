from flask import Flask, request
import requests
import re

app = Flask(__name__)

VERIFY_TOKEN = "mi_token_secreto"
WHATSAPP_TOKEN = ""
PHONE_NUMBER_ID = ""

def enviar_mensaje(numero, mensaje):
    url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "messaging_product": "whatsapp",
        "to": numero,
        "type": "text",
        "text": {"body": mensaje}
    }
    requests.post(url, headers=headers, json=data)

def parsear_compra(mensaje):
    patron = r'\$?\s?(\d+(?:\.\d{1,2})?)'
    match = re.search(patron, mensaje)
    if not match:
        return None
    monto = float(match.group(1))
    CATEGORIAS = {
        "supermercado": "Alimentacion",
        "comida": "Alimentacion",
        "restaurante": "Alimentacion",
        "farmacia": "Salud",
        "medicamento": "Salud",
        "gasolina": "Transporte",
        "uber": "Transporte",
        "ropa": "Vestimenta",
        "netflix": "Entretenimiento",
        "cine": "Entretenimiento",
    }
    categoria = "General"
    for palabra, cat in CATEGORIAS.items():
        if palabra in mensaje.lower():
            categoria = cat
            break
    return {"descripcion": mensaje, "monto": monto, "categoria": categoria}

@app.route("/webhook", methods=["GET"])
def verificar():
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if token == VERIFY_TOKEN:
        return challenge
    return "Token invalido", 403

@app.route("/webhook", methods=["POST"])
def recibir_mensaje():
    data = request.json
    try:
        mensaje_info = data["entry"][0]["changes"][0]["value"]["messages"][0]
        numero = mensaje_info["from"]
        mensaje = mensaje_info["text"]["body"].strip()

        if mensaje.lower() == "ayuda":
            respuesta = (
                "Comandos disponibles:\n\n"
                "Para registrar escribe:\n"
                "Supermercado 350\n"
                "Farmacia 150\n\n"
                "resumen - Ver ultimas compras\n"
                "total - Gasto del mes\n"
                "ayuda - Ver este menu"
            )
        else:
            datos = parsear_compra(mensaje)
            if datos:
                respuesta = (
                    f"Compra registrada:\n"
                    f"Descripcion: {datos['descripcion']}\n"
                    f"Monto: ${datos['monto']:.2f}\n"
                    f"Categoria: {datos['categoria']}"
                )
            else:
                respuesta = "No entendi el mensaje. Escribe ayuda para ver como registrar."
        enviar_mensaje(numero, respuesta)
    except Exception as e:
        print(f"Error: {e}")
    return "OK", 200

if __name__ == "__main__":
    app.run(debug=True, port=5000)

