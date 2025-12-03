# Micro-servicio de Pagos y Carrito

Micro-servicio simple en Python con Flask que proporciona una interfaz para redirigir al sistema de pagos y simula un servicio de carrito.

## Características

- ✅ Endpoint principal con botón de pago
- ✅ Health check endpoint
- ✅ CORS habilitado
- ✅ Interfaz responsive
- ✅ API de carrito con datos de ejemplo

## Instalación

1. Instalar dependencias:
```bash
pip install -r requirements.txt
```

## Uso

1. Ejecutar el servidor:
```bash
python main.py
```

2. Acceder a:
   - Página principal: http://localhost:5000
   - Health check: http://localhost:5000/health

## Configuración

Para cambiar la URL del backend de pagos, edita las variables en `main.py`:

```python
FRONTEND_PAYMENT_URL = "https://localhost:6060/"
BACKEND_API_URL = "https://localhost:6161/api"
```

## Endpoints

### Interfaz Web
- `GET /` - Página principal con botón de pago
- `GET /health` - Health check del servicio

### API de Inicialización de Pago
- `POST /api/iniciar-pago` - Inicia el proceso de pago

### API v1 - Carrito

#### Obtener Carrito por Comprador (Igual que en el Swagger de Carrito)
```
GET /api/v1/carrito/obtenerCarro/{compradorId}
```

**Respuesta 200 (Carrito encontrado):**
```json
{
  "id": 1,
  "compradorId": "user_001",
  "total": 59997,
  "items": [
    {
      "productoId": 101,
      "cantidad": 3,
      "precio": 19999,
      "name": "Collar luminiscente",
      "description": "Collar LED para mascotas con luz intermitente",
      "category": "accesorios",
      "imageUrl": "https://ejemplo.com/collar.jpg",
      "quantity": 50
    }
  ],
  "createdAt": "2025-11-20T21:45:00Z",
  "updatedAt": "2025-11-20T21:47:35Z"
}
```

**Respuesta 404 (Carrito no encontrado):**
```json
{
  "statusCode": 404,
  "message": "Carrito para el comprador user_abc123 no encontrado.",
  "error": "Not Found"
}
```

## Datos de Ejemplo

Los datos de ejemplo se encuentran en el directorio `data/`:

- `carritos.json` - Carritos de compra con productos
- `usuarios.json` - Información de usuarios

### Usuarios disponibles para testing:
- `user_001` - Juan Pérez
- `user_002` - María González
- `user_003` - Carlos Rodríguez
- `user_004` - Ana Martínez
- `user_005` - Pedro Sánchez
