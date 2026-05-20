
import asyncio
import threading

from flask import Flask, render_template, request, jsonify
from bleak import BleakClient

# =========================
# CONFIG BLE
# =========================

ADDRESS = "C9:27:B7:58:F0:A3"

UART_RX_UUID = "6E400003-B5A3-F393-E0A9-E50E24DCCA9E"

client = None

# =========================
# FLASK
# =========================

app = Flask(__name__)

# =========================
# CONEXION BLE
# =========================

async def conectar_microbit():

    global client

    try:

        client = BleakClient(ADDRESS)

        await client.connect()

        print("Microbit conectada ✅")

    except Exception as e:

        print("Error BLE:", e)


# =========================
# ENVIAR MENSAJE
# =========================

async def enviar_ble(mensaje):

    global client

    if client and client.is_connected:

        datos = mensaje + "\n"

        await client.write_gatt_char(
            UART_RX_UUID,
            datos.encode()
        )

        print("Mensaje enviado:", mensaje)


# =========================
# INICIAR BLE
# =========================

threading.Thread(
    target=lambda:
    asyncio.run(conectar_microbit())
).start()


# =========================
# RUTAS
# =========================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/enviar", methods=["POST"])
def enviar():

    data = request.json

    mensaje = data.get("mensaje")

    if mensaje:

        threading.Thread(
            target=lambda:
            asyncio.run(enviar_ble(mensaje))
        ).start()

        return jsonify({
            "success": True,
            "mensaje": mensaje
        })

    return jsonify({
        "success": False
    })


# =========================
# MAIN
# =========================

if __name__ == "__main__":
    app.run(debug=True)


