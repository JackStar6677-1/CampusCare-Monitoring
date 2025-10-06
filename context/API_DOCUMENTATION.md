# Documentación de API - CampusCare

## Información General

La API de CampusCare está construida con Django REST Framework y proporciona endpoints RESTful para todos los módulos de la aplicación.

### Base URL
- Desarrollo: `http://localhost:8000/api/`
- Producción: `https://yourdomain.com/api/`

### Autenticación
La API utiliza autenticación basada en sesiones y tokens. Los usuarios deben estar autenticados a través de Google OAuth 2.0.

### Formato de Respuesta
Todas las respuestas están en formato JSON.

## Endpoints de Autenticación

### Información del Usuario
```http
GET /api/auth/user/info/
```

**Respuesta:**
```json
{
  "id": 1,
  "username": "usuario@institucion.com",
  "email": "usuario@institucion.com",
  "first_name": "Juan",
  "last_name": "Pérez",
  "full_name": "Juan Pérez",
  "role": "usuario",
  "photo": "/media/user_photos/profile.jpg",
  "is_active": true,
  "date_joined": "2024-01-01T00:00:00Z"
}
```

### Perfil del Usuario
```http
GET /api/auth/user/profile/
PUT /api/auth/user/profile/
```

**Respuesta (GET):**
```json
{
  "id": 1,
  "username": "usuario@institucion.com",
  "email": "usuario@institucion.com",
  "first_name": "Juan",
  "last_name": "Pérez",
  "full_name": "Juan Pérez",
  "role": "usuario",
  "photo": "/media/user_photos/profile.jpg"
}
```

## Endpoints de Recorridos Virtuales

### Listar Recorridos
```http
GET /api/tours/
```

**Respuesta:**
```json
[
  {
    "id": 1,
    "title": "Recorrido Biblioteca Central",
    "description": "Tour virtual por la biblioteca principal",
    "thumbnail": "/media/tours/thumbnails/biblioteca.jpg",
    "is_active": true,
    "created_by_name": "Admin User",
    "slides_count": 5,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

### Obtener Recorrido Específico
```http
GET /api/tours/{id}/
```

**Respuesta:**
```json
{
  "id": 1,
  "title": "Recorrido Biblioteca Central",
  "description": "Tour virtual por la biblioteca principal",
  "thumbnail": "/media/tours/thumbnails/biblioteca.jpg",
  "is_active": true,
  "created_by_name": "Admin User",
  "slides": [
    {
      "id": 1,
      "title": "Entrada Principal",
      "description": "Vista frontal de la biblioteca",
      "image": "/media/tours/slides/entrada.jpg",
      "order": 1,
      "is_active": true,
      "hotspots": [
        {
          "id": 1,
          "title": "Recepción",
          "description": "Área de información y préstamos",
          "hotspot_type": "info",
          "x_position": 25.5,
          "y_position": 40.2,
          "metadata": {},
          "is_active": true
        }
      ],
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "created_at": "2024-01-01T00:00:00Z",
  "updated_at": "2024-01-01T00:00:00Z"
}
```

### Crear Recorrido
```http
POST /api/tours/
```

**Payload:**
```json
{
  "title": "Nuevo Recorrido",
  "description": "Descripción del recorrido",
  "thumbnail": null,
  "is_active": true
}
```

### Obtener Diapositivas de un Recorrido
```http
GET /api/tours/{id}/slides/
```

**Respuesta:**
```json
{
  "tour": {
    "id": 1,
    "title": "Recorrido Biblioteca Central",
    "description": "Tour virtual por la biblioteca principal"
  },
  "slides": [
    {
      "id": 1,
      "title": "Entrada Principal",
      "description": "Vista frontal de la biblioteca",
      "image": "/media/tours/slides/entrada.jpg",
      "order": 1,
      "is_active": true,
      "hotspots": [],
      "created_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

## Endpoints de Mantenimiento

### Dashboard de Mantenimiento
```http
GET /api/maintenance/dashboard/
```

**Respuesta:**
```json
{
  "total_rooms": 15,
  "total_devices": 120,
  "active_reports": 3,
  "devices_by_status": {
    "green": 110,
    "yellow": 8,
    "red": 2
  },
  "rooms_by_status": {
    "green": 12,
    "yellow": 2,
    "red": 1
  },
  "recent_reports": [
    {
      "id": 1,
      "title": "PC sin conexión",
      "description": "El computador de la sala 201 no tiene conexión a internet",
      "report_type": "fault",
      "priority": "high",
      "status": "open",
      "device": 1,
      "device_name": "PC-201-01",
      "room_name": "Sala 201",
      "reported_by": 1,
      "reported_by_name": "Juan Pérez",
      "assigned_to": 2,
      "assigned_to_name": "Carlos Admin",
      "metadata": {},
      "created_at": "2024-01-01T10:00:00Z",
      "updated_at": "2024-01-01T10:00:00Z",
      "resolved_at": null
    }
  ],
  "room_status_summary": [
    {
      "id": 1,
      "name": "Sala 201",
      "building": "Edificio A",
      "status": "yellow",
      "devices_count": 8,
      "active_reports": 1
    }
  ]
}
```

### Listar Salas
```http
GET /api/maintenance/rooms/
```

**Respuesta:**
```json
[
  {
    "id": 1,
    "name": "Sala 201",
    "description": "Aula de informática",
    "floor": "2",
    "building": "Edificio A",
    "capacity": 30,
    "is_active": true,
    "status": "yellow",
    "devices_count": 8,
    "active_reports_count": 1,
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
]
```

### Listar Dispositivos
```http
GET /api/maintenance/devices/
```

**Respuesta:**
```json
[
  {
    "id": 1,
    "name": "PC-201-01",
    "device_type": "pc",
    "room": 1,
    "room_name": "Sala 201",
    "ip_address": "192.168.1.101",
    "mac_address": "00:1B:44:11:3A:B7",
    "status": "green",
    "last_check": "2024-01-01T09:30:00Z",
    "is_active": true,
    "reports_count": 0,
    "latest_metrics": [],
    "created_at": "2024-01-01T00:00:00Z"
  }
]
```

### Listar Reportes
```http
GET /api/maintenance/reports/
```

**Respuesta:**
```json
[
  {
    "id": 1,
    "title": "PC sin conexión",
    "description": "El computador de la sala 201 no tiene conexión a internet",
    "report_type": "fault",
    "priority": "high",
    "status": "open",
    "device": 1,
    "device_name": "PC-201-01",
    "room_name": "Sala 201",
    "reported_by": 1,
    "reported_by_name": "Juan Pérez",
    "assigned_to": 2,
    "assigned_to_name": "Carlos Admin",
    "metadata": {
      "error_code": "NET001",
      "last_seen": "2024-01-01T09:00:00Z"
    },
    "created_at": "2024-01-01T10:00:00Z",
    "updated_at": "2024-01-01T10:00:00Z",
    "resolved_at": null
  }
]
```

### Crear Reporte
```http
POST /api/maintenance/reports/
```

**Payload:**
```json
{
  "title": "Nuevo problema",
  "description": "Descripción del problema encontrado",
  "report_type": "fault",
  "priority": "medium",
  "device": 1,
  "metadata": {
    "error_code": "HW001",
    "severity": "medium"
  }
}
```

### Actualizar Estado de Dispositivo
```http
POST /api/maintenance/devices/{id}/status/
```

**Payload:**
```json
{
  "status": "red"
}
```

**Respuesta:**
```json
{
  "id": 1,
  "name": "PC-201-01",
  "device_type": "pc",
  "room": 1,
  "room_name": "Sala 201",
  "ip_address": "192.168.1.101",
  "mac_address": "00:1B:44:11:3A:B7",
  "status": "red",
  "last_check": "2024-01-01T10:15:00Z",
  "is_active": true,
  "reports_count": 1,
  "latest_metrics": [],
  "created_at": "2024-01-01T00:00:00Z"
}
```

## Códigos de Estado HTTP

- `200 OK` - Solicitud exitosa
- `201 Created` - Recurso creado exitosamente
- `400 Bad Request` - Datos de entrada inválidos
- `401 Unauthorized` - Usuario no autenticado
- `403 Forbidden` - Sin permisos para la acción
- `404 Not Found` - Recurso no encontrado
- `500 Internal Server Error` - Error del servidor

## Manejo de Errores

### Formato de Error
```json
{
  "error": "Descripción del error",
  "detail": "Detalles adicionales del error",
  "field_errors": {
    "field_name": ["Error específico del campo"]
  }
}
```

### Ejemplos de Errores

**Error de validación:**
```json
{
  "title": ["Este campo es obligatorio."],
  "device": ["Dispositivo inválido."]
}
```

**Error de permisos:**
```json
{
  "error": "No tienes permisos para realizar esta acción",
  "detail": "Solo los administradores pueden crear recorridos"
}
```

## Paginación

Los endpoints de listado soportan paginación:

**Parámetros:**
- `page` - Número de página (por defecto: 1)
- `page_size` - Tamaño de página (por defecto: 20)

**Respuesta paginada:**
```json
{
  "count": 150,
  "next": "http://localhost:8000/api/tours/?page=3",
  "previous": "http://localhost:8000/api/tours/?page=1",
  "results": [...]
}
```

## Filtros y Búsqueda

### Recorridos
- `is_active` - Filtrar por estado activo
- `search` - Búsqueda en título y descripción

### Dispositivos
- `room` - Filtrar por sala
- `device_type` - Filtrar por tipo de dispositivo
- `status` - Filtrar por estado

### Reportes
- `status` - Filtrar por estado del reporte
- `priority` - Filtrar por prioridad
- `device` - Filtrar por dispositivo

**Ejemplo:**
```http
GET /api/maintenance/devices/?room=1&status=red
```

## Rate Limiting

- **API general**: 10 requests por segundo
- **Login**: 5 requests por minuto
- **Uploads**: 3 requests por minuto

Los headers de respuesta incluyen información sobre el rate limiting:
- `X-RateLimit-Limit` - Límite de requests
- `X-RateLimit-Remaining` - Requests restantes
- `X-RateLimit-Reset` - Tiempo de reset del contador


