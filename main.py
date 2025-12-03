from flask import Flask, render_template_string, request, jsonify # type: ignore
from flask_cors import CORS # type: ignore
import requests # type: ignore
import urllib3 # type: ignore
import json # type: ignore
import os # type: ignore

# Deshabilitar warnings de SSL para desarrollo
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)
CORS(app)

# URLs del sistema de pagos
FRONTEND_PAYMENT_URL = "https://localhost:6060/"
BACKEND_API_URL = "https://localhost:6161/api"

# Ruta al directorio de datos
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')

def load_carritos():
    """Cargar datos de carritos desde el archivo JSON"""
    try:
        with open(os.path.join(DATA_DIR, 'carritos.json'), 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('carritos', [])
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Servicio de Pagos</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            margin: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        }
        .container {
            background: white;
            padding: 40px;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            text-align: center;
            max-width: 500px;
        }
        h1 {
            color: #333;
            margin-bottom: 20px;
        }
        p {
            color: #666;
            margin-bottom: 30px;
            line-height: 1.6;
        }
        .btn-payment {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 40px;
            font-size: 18px;
            border-radius: 5px;
            cursor: pointer;
            transition: transform 0.2s, box-shadow 0.2s;
            text-decoration: none;
            display: inline-block;
        }
        .btn-payment:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(102, 126, 234, 0.4);
        }
        .btn-payment:active {
            transform: translateY(0);
        }
        .info {
            margin-top: 30px;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 5px;
            font-size: 14px;
            color: #555;
        }
        .input-group {
            margin-bottom: 20px;
        }
        input[type='text'] {
            padding: 10px;
            font-size: 16px;
            border-radius: 5px;
            border: 1px solid #ccc;
            width: 80%;
            margin-bottom: 10px;
        }
    </style>
    <script>
        function iniciarPago() {
            const idCarrito = document.getElementById('idCarrito').value || '123';
            const idUsuario = document.getElementById('idUsuario').value || '456';
            
            // Enviar datos al endpoint del micro-servicio
            fetch('/api/iniciar-pago', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    ID_Carrito: idCarrito,
                    ID_Usuario: idUsuario
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    // Redirigir al frontend de pagos
                    window.location.href = data.redirect_url;
                } else {
                    alert('Error: ' + data.message);
                }
            })
            .catch(error => {
                alert('Error al iniciar el pago: ' + error);
            });
        }
    </script>
</head>
<body>
    <div class="container">
        <h1>🛒 Servicio de Pagos</h1>
        <p>Bienvenido al servicio de procesamiento de pagos. Ingresa los datos y haz clic en el botón para iniciar tu transacción de forma segura.</p>
        <div class="input-group">
            <input type="text" id="idCarrito" placeholder="ID Carrito (ej: 123)" />
            <input type="text" id="idUsuario" placeholder="ID Usuario (ej: 456)" />
        </div>
        <button class="btn-payment" onclick="iniciarPago()">Iniciar Pago</button>
</html>
"""

@app.route('/')
def index():
    """Página principal con botón de pago"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/iniciar-pago', methods=['POST'])
def iniciar_pago():
    """Endpoint que recibe ID_Carrito e ID_Usuario, envía al backend y redirige al frontend"""
    try:
        data = request.get_json()
        id_carrito = data.get('ID_Carrito')
        id_usuario = data.get('ID_Usuario')
        
        if not id_carrito or not id_usuario:
            return jsonify({
                "success": False,
                "message": "ID_Carrito e ID_Usuario son requeridos"
            }), 400
        
        print(f"🛒 Pago iniciado - Carrito: {id_carrito}, Usuario: {id_usuario}")
        
        # Enviar POST al backend API de pagos con los datos
        try:
            response = requests.post(
                f"{BACKEND_API_URL}/pagos/inicializar",
                json={
                    "ID_Carrito": id_carrito,
                    "ID_Usuario": id_usuario
                },
                headers={
                    "Content-Type": "application/json",
                    "x-session-id": f"session_{id_carrito}_{id_usuario}",
                    "x-user-id": id_usuario
                },
                timeout=10,
                verify=False  # Para desarrollo con HTTPS autofirmado
            )
            print(f"✅ Respuesta del backend: {response.status_code}")
            print(f"📦 Datos: {response.text}")
        except requests.exceptions.RequestException as e:
            print(f"⚠️ Backend no disponible, continuando con redirección: {str(e)}")
        
        # Construir URL de redirección con los IDs como query params
        redirect_url = f"{FRONTEND_PAYMENT_URL}?idCarrito={id_carrito}&idUsuario={id_usuario}"
        
        return jsonify({
            "success": True,
            "message": "Pago iniciado correctamente",
            "redirect_url": redirect_url,
            "data": {
                "ID_Carrito": id_carrito,
                "ID_Usuario": id_usuario
            }
        }), 200
        
    except Exception as e:
        return jsonify({
            "success": False,
            "message": f"Error al procesar el pago: {str(e)}"
        }), 500

@app.route('/health')
def health():
    """Endpoint de health check"""
    return {"status": "ok", "service": "payment-gateway"}

# ============================================
# API v1 - Carrito
# ============================================

@app.route('/api/v1/carrito/obtenerCarro/<string:carrito_id>', methods=['GET'])
def obtener_carrito(carrito_id):
    """
    GET /api/v1/carrito/obtenerCarro/{carritoId}
    Obtiene el carrito por su ID
    
    Retorna:
        200: Carrito encontrado con lista de productos
        404: Carrito no encontrado
    """
    try:
        carritos = load_carritos()
        
        # Buscar carrito por ID (puede ser string o int)
        carrito = next(
            (c for c in carritos if str(c.get('id')) == str(carrito_id)),
            None
        )
        
        if carrito:
            print(f"✅ Carrito encontrado con ID: {carrito_id}")
            return jsonify(carrito), 200
        else:
            print(f"❌ Carrito no encontrado con ID: {carrito_id}")
            return jsonify({
                "statusCode": 404,
                "message": f"Carrito con ID {carrito_id} no encontrado.",
                "error": "Not Found"
            }), 404
            
    except Exception as e:
        print(f"⚠️ Error al obtener carrito: {str(e)}")
        return jsonify({
            "statusCode": 500,
            "message": f"Error interno del servidor: {str(e)}",
            "error": "Internal Server Error"
        }), 500

if __name__ == '__main__':
    # Servidor de desarrollo
    app.run(host='0.0.0.0', port=5000, debug=True)
