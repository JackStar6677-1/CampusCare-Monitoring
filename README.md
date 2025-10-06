# CampusCare - Sistema de Monitoreo Inteligente

Sistema de monitoreo y gestión para laboratorios de computación con integración Veyon, tours virtuales y mantenimiento inteligente.

## Características Principales

- **Monitoreo Inteligente**: Seguimiento automático de dispositivos y métricas del sistema
- **Tours Virtuales**: Creación y gestión de recorridos virtuales interactivos
- **Mapeo Físico**: Mapeo automático de dispositivos por posición física
- **Integración Veyon**: Gestión de aulas de computación con [Veyon](https://github.com/veyon/veyon/) - software libre para monitoreo de computadoras
- **PWA**: Aplicación web progresiva con soporte offline
- **API REST**: API completa para integración con otros sistemas

## Requisitos del Sistema

### Desarrollo
- Python 3.11+
- Node.js 16+ (para PWA)
- SQLite (incluido)
- Git

### Producción
- Python 3.11+
- PostgreSQL 12+
- Nginx
- Docker & Docker Compose (recomendado)

## Instalación y Configuración

### Para el Equipo de Desarrollo

1. **Clonar el repositorio**
```bash
git clone https://github.com/JackStar6677-1/CampusCare-Monitoring.git
cd CampusCare-Monitoring
```

2. **Configurar automáticamente (incluye credenciales OAuth)**
```bash
make setup-team
```

3. **Instalar dependencias y configurar**
```bash
make install
make setup
```

4. **Ejecutar en desarrollo**
```bash
make dev
```

### Desarrollo Local (Manual)

1. **Clonar el repositorio**
```bash
git clone https://github.com/JackStar6677-1/CampusCare-Monitoring.git
cd CampusCare-Monitoring
```

2. **Crear entorno virtual**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **Instalar dependencias**
```bash
pip install -r requirements.txt
```

4. **Configurar variables de entorno**
```bash
# Copiar archivo de configuración local
cp env.local .env
```

5. **Configurar base de datos**
```bash
python manage.py migrate
python manage.py createsuperuser
```

6. **Recopilar archivos estáticos**
```bash
python manage.py collectstatic
```

7. **Ejecutar servidor de desarrollo**
```bash
python manage.py runserver
```

La aplicación estará disponible en `http://localhost:8000`

### Producción con Docker

1. **Configurar variables de entorno**
```bash
# Editar archivo de producción
cp env.prod .env
# Configurar variables necesarias en .env
```

2. **Construir y ejecutar contenedores**
```bash
docker-compose up -d --build
```

3. **Verificar estado**
```bash
docker-compose ps
docker-compose logs
```

### Producción en Servidor AMP (Cubecoders)

1. **Subir archivos al servidor**
```bash
# Usar FTP/SFTP para subir archivos
# Asegurar que .env esté configurado correctamente
```

2. **Configurar base de datos PostgreSQL**
```sql
CREATE DATABASE campuscare;
CREATE USER campuscare_user WITH PASSWORD 'tu_password';
GRANT ALL PRIVILEGES ON DATABASE campuscare TO campuscare_user;
```

3. **Configurar Nginx**
```nginx
server {
    listen 80;
    server_name tu-dominio.com;
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location /static/ {
        alias /ruta/a/tu/proyecto/staticfiles/;
    }
    
    location /media/ {
        alias /ruta/a/tu/proyecto/media/;
    }
}
```

4. **Configurar SSL (HTTPS)**
```bash
# Usar Let's Encrypt
sudo certbot --nginx -d tu-dominio.com
```

## Uso del Sistema

### Acceso Inicial

1. Abrir navegador en `http://localhost:8000` (desarrollo) o tu dominio (producción)
2. Hacer clic en "Sign in with Google"
3. Autorizar la aplicación
4. Serás redirigido al dashboard principal

### Dashboard Principal

El dashboard muestra:
- **Estadísticas generales**: Salas, dispositivos, reportes activos
- **Estado de las salas**: Vista en tiempo real del estado de cada sala
- **Reportes recientes**: Últimos reportes de mantenimiento
- **Módulos principales**: Acceso a tours virtuales y mantenimiento

### Módulo de Mantenimiento

#### Gestión de Salas
- Crear y configurar salas de computación
- Asignar dispositivos a salas
- Configurar capacidades y descripciones

#### Monitoreo de Dispositivos
- Vista en tiempo real del estado de dispositivos
- Métricas de CPU, memoria, disco y red
- Alertas automáticas por estado crítico
- Mapeo físico de dispositivos

#### Reportes de Mantenimiento
- Crear reportes de problemas
- Asignar prioridades (baja, media, alta)
- Seguimiento de resolución
- Historial de mantenimiento

### Módulo de Tours Virtuales

#### Crear Tours
1. Ir a "Recorridos Virtuales" en el dashboard
2. Hacer clic en "Crear Nuevo Tour"
3. Configurar título y descripción
4. Subir imágenes para cada slide
5. Agregar hotspots interactivos

#### Gestionar Slides
- Arrastrar y soltar para reordenar
- Editar títulos y descripciones
- Configurar transiciones
- Agregar hotspots informativos

## API REST

### Autenticación
```bash
# Obtener token de autenticación
curl -X POST http://localhost:8000/api/auth/google_login/
```

### Endpoints Principales

#### Salas
```bash
# Listar salas
GET /api/maintenance/rooms/

# Crear sala
POST /api/maintenance/rooms/
{
    "name": "Sala 101",
    "description": "Sala de computación",
    "capacity": 30
}
```

#### Dispositivos
```bash
# Listar dispositivos
GET /api/maintenance/devices/

# Crear dispositivo
POST /api/maintenance/devices/
{
    "name": "PC-01",
    "device_type": "computer",
    "room": 1,
    "mac_address": "00:11:22:33:44:55",
    "ip_address": "192.168.1.100"
}
```

#### Reportes
```bash
# Listar reportes
GET /api/maintenance/reports/

# Crear reporte
POST /api/maintenance/reports/
{
    "device": 1,
    "issue_type": "hardware",
    "description": "Problema con el teclado",
    "priority": "medium"
}
```

### Health Check
```bash
# Verificar estado del sistema
GET /api/maintenance/health/
```

## Scripts de Mantenimiento

### Backup de Base de Datos
```bash
python scripts/backup_database.py
```

### Monitoreo del Sistema
```bash
python scripts/monitor_system.py
```

### Cliente de Monitoreo
```bash
# Configurar en cada PC cliente
python monitor_client.py
```

## Configuración Avanzada

### Variables de Entorno

#### Desarrollo (.env)
```env
DEBUG=True
SECRET_KEY=tu-secret-key-desarrollo
DATABASE_URL=sqlite:///db.sqlite3
ALLOWED_HOSTS=localhost,127.0.0.1
GOOGLE_OAUTH2_CLIENT_ID=tu-client-id
GOOGLE_OAUTH2_CLIENT_SECRET=tu-client-secret
CORS_ALLOW_ALL_ORIGINS=True
```

#### Producción (.env)
```env
DEBUG=False
SECRET_KEY=tu-secret-key-produccion
DATABASE_URL=postgresql://usuario:password@localhost:5432/campuscare
ALLOWED_HOSTS=tu-dominio.com
GOOGLE_OAUTH2_CLIENT_ID=tu-client-id
GOOGLE_OAUTH2_CLIENT_SECRET=tu-client-secret
CORS_ALLOW_ALL_ORIGINS=False
VAPID_PUBLIC_KEY=tu-vapid-public-key
VAPID_PRIVATE_KEY=tu-vapid-private-key
```

### Configuración de Google OAuth

1. Ir a [Google Cloud Console](https://console.cloud.google.com/)
2. Crear un nuevo proyecto o seleccionar existente
3. Habilitar Google+ API
4. Crear credenciales OAuth 2.0
5. Configurar URIs de redirección:
   - Desarrollo: `http://localhost:8000/auth/complete/google-oauth2/`
   - Producción: `https://tu-dominio.com/auth/complete/google-oauth2/`

### Configuración de Veyon

1. Instalar Veyon en todos los PCs
2. Configurar claves de autenticación
3. Configurar red y puertos
4. Usar scripts de mapeo físico incluidos

## Solución de Problemas

### Problemas Comunes

#### Error de Base de Datos
```bash
# Verificar conexión
python manage.py dbshell

# Aplicar migraciones
python manage.py migrate
```

#### Error de Archivos Estáticos
```bash
# Recopilar archivos estáticos
python manage.py collectstatic --clear
```

#### Error de Permisos
```bash
# Verificar permisos de archivos
chmod -R 755 staticfiles/
chmod -R 755 media/
```

### Logs del Sistema

Los logs se guardan en:
- `logs/django.log` - Logs de Django
- `logs/system_report_*.json` - Reportes del sistema
- `logs/backup_*.sql` - Backups de base de datos

### Monitoreo

```bash
# Verificar estado del sistema
curl http://localhost:8000/api/maintenance/health/

# Ver logs en tiempo real
tail -f logs/django.log
```

## Desarrollo

### Ejecutar Tests
```bash
# Instalar dependencias de testing
pip install -r requirements-test.txt

# Ejecutar todos los tests
pytest

# Ejecutar tests específicos
pytest tests/test_models.py
```

### Estructura del Proyecto
```
MonitoreoStudents/
├── apps/
│   ├── accounts/          # Gestión de usuarios
│   ├── maintenance/       # Módulo de mantenimiento
│   └── tours/            # Módulo de tours virtuales
├── campuscare/           # Configuración principal
├── static/              # Archivos estáticos
├── templates/           # Plantillas HTML
├── tests/               # Tests del sistema
├── scripts/             # Scripts de mantenimiento
├── docker-compose.yml   # Configuración Docker
├── Dockerfile          # Imagen Docker
└── requirements.txt    # Dependencias Python
```

## Contribución

1. Fork del repositorio
2. Crear rama para nueva funcionalidad
3. Hacer commit de cambios
4. Crear Pull Request

## Licencia

Este proyecto está bajo la licencia MIT. Ver `LICENSE` para más detalles.

## Soporte

Para soporte técnico o preguntas:
- Crear issue en GitHub
- Contactar al equipo de desarrollo
- Revisar documentación en `/docs`

---

**CampusCare** - Sistema de Monitoreo Inteligente para Laboratorios de Computación