# Guía de Despliegue - CampusCare

## Información General

Esta guía detalla el proceso de despliegue de CampusCare en diferentes entornos, desde desarrollo local hasta producción en servidores AMP (CubeCoders).

## Entornos de Despliegue

### 1. Desarrollo Local

**Requisitos:**
- Python 3.11+
- PostgreSQL 15+ (opcional, puede usar SQLite)
- Git

**Pasos:**

1. **Clonar repositorio**
   ```bash
   git clone <repository-url>
   cd campuscare
   ```

2. **Configurar entorno virtual**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # o
   venv\Scripts\activate     # Windows
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**
   ```bash
   cp env.local .env
   # Editar .env con configuraciones locales
   ```

5. **Configurar base de datos**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Iniciar servidor**
   ```bash
   python manage.py runserver
   ```

**URLs de acceso:**
- Aplicación: http://localhost:8000
- Admin: http://localhost:8000/admin

### 2. Desarrollo con Docker

**Requisitos:**
- Docker
- Docker Compose

**Pasos:**

1. **Configurar variables de entorno**
   ```bash
   cp env.local .env
   ```

2. **Construir y ejecutar**
   ```bash
   docker-compose up --build
   ```

3. **Ejecutar migraciones**
   ```bash
   docker-compose exec web python manage.py migrate
   docker-compose exec web python manage.py createsuperuser
   ```

### 3. Producción con Docker

**Requisitos:**
- Servidor con Docker y Docker Compose
- Dominio configurado (opcional)
- Certificados SSL (opcional)

**Pasos:**

1. **Preparar servidor**
   ```bash
   # Actualizar sistema
   sudo apt update && sudo apt upgrade -y
   
   # Instalar Docker
   curl -fsSL https://get.docker.com -o get-docker.sh
   sh get-docker.sh
   
   # Instalar Docker Compose
   sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
   sudo chmod +x /usr/local/bin/docker-compose
   ```

2. **Subir código al servidor**
   ```bash
   # Usando SCP
   scp -r . user@server:/opt/campuscare/
   
   # O usando Git
   git clone <repository-url> /opt/campuscare
   ```

3. **Configurar variables de producción**
   ```bash
   cd /opt/campuscare
   cp env.prod .env
   nano .env  # Editar configuraciones
   ```

4. **Configurar SSL (opcional)**
   ```bash
   # Crear directorio para certificados
   mkdir -p ssl
   
   # Copiar certificados SSL
   cp your-cert.pem ssl/cert.pem
   cp your-key.pem ssl/key.pem
   
   # Editar nginx.conf para habilitar HTTPS
   nano nginx.conf
   ```

5. **Desplegar aplicación**
   ```bash
   docker-compose up -d
   ```

6. **Verificar despliegue**
   ```bash
   docker-compose ps
   docker-compose logs -f web
   ```

## Configuración en Servidor AMP (CubeCoders)

### Preparación del Servidor

1. **Acceder al panel AMP**
   - Login en el panel de control
   - Crear nueva instancia de aplicación

2. **Configurar entorno**
   ```bash
   # Crear directorio de aplicación
   mkdir -p /home/amp/instances/campuscare
   cd /home/amp/instances/campuscare
   ```

3. **Subir archivos**
   ```bash
   # Usando SCP desde tu máquina local
   scp -r . amp@your-server:/home/amp/instances/campuscare/
   ```

### Configuración de Base de Datos

1. **Crear base de datos PostgreSQL**
   ```bash
   # Acceder a PostgreSQL
   sudo -u postgres psql
   
   # Crear usuario y base de datos
   CREATE USER campuscare WITH PASSWORD 'secure_password';
   CREATE DATABASE campuscare OWNER campuscare;
   GRANT ALL PRIVILEGES ON DATABASE campuscare TO campuscare;
   \q
   ```

2. **Configurar variables de entorno**
   ```bash
   cd /home/amp/instances/campuscare
   cp env.prod .env
   nano .env
   ```

   **Variables importantes:**
   ```bash
   DEBUG=False
   DATABASE_URL=postgres://campuscare:secure_password@localhost:5432/campuscare
   ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com
   SECRET_KEY=your-very-secure-secret-key
   ```

### Configuración de Nginx

1. **Crear configuración de sitio**
   ```bash
   sudo nano /etc/nginx/sites-available/campuscare
   ```

2. **Contenido de la configuración:**
   ```nginx
   server {
       listen 80;
       server_name yourdomain.com www.yourdomain.com;
       
       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }
       
       location /static/ {
           alias /home/amp/instances/campuscare/staticfiles/;
           expires 1y;
           add_header Cache-Control "public, immutable";
       }
       
       location /media/ {
           alias /home/amp/instances/campuscare/media/;
           expires 1M;
           add_header Cache-Control "public";
       }
   }
   ```

3. **Habilitar sitio**
   ```bash
   sudo ln -s /etc/nginx/sites-available/campuscare /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl reload nginx
   ```

### Configuración de SSL con Let's Encrypt

1. **Instalar Certbot**
   ```bash
   sudo apt install certbot python3-certbot-nginx
   ```

2. **Obtener certificado**
   ```bash
   sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
   ```

3. **Verificar renovación automática**
   ```bash
   sudo certbot renew --dry-run
   ```

### Despliegue con Gunicorn

1. **Crear archivo de configuración Gunicorn**
   ```bash
   nano /home/amp/instances/campuscare/gunicorn.conf.py
   ```

2. **Contenido:**
   ```python
   bind = "127.0.0.1:8000"
   workers = 3
   worker_class = "sync"
   worker_connections = 1000
   timeout = 120
   keepalive = 2
   max_requests = 1000
   max_requests_jitter = 100
   preload_app = True
   ```

3. **Crear script de inicio**
   ```bash
   nano /home/amp/instances/campuscare/start.sh
   ```

4. **Contenido:**
   ```bash
   #!/bin/bash
   cd /home/amp/instances/campuscare
   source venv/bin/activate
   python manage.py collectstatic --noinput
   python manage.py migrate
   gunicorn campuscare.wsgi:application -c gunicorn.conf.py
   ```

5. **Hacer ejecutable**
   ```bash
   chmod +x start.sh
   ```

### Configuración como Servicio Systemd

1. **Crear archivo de servicio**
   ```bash
   sudo nano /etc/systemd/system/campuscare.service
   ```

2. **Contenido:**
   ```ini
   [Unit]
   Description=CampusCare Web Application
   After=network.target

   [Service]
   Type=exec
   User=amp
   Group=amp
   WorkingDirectory=/home/amp/instances/campuscare
   ExecStart=/home/amp/instances/campuscare/start.sh
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=multi-user.target
   ```

3. **Habilitar y iniciar servicio**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable campuscare
   sudo systemctl start campuscare
   sudo systemctl status campuscare
   ```

## Monitoreo y Mantenimiento

### Logs

1. **Ver logs de la aplicación**
   ```bash
   tail -f /home/amp/instances/campuscare/logs/campuscare.log
   ```

2. **Ver logs de Nginx**
   ```bash
   sudo tail -f /var/log/nginx/access.log
   sudo tail -f /var/log/nginx/error.log
   ```

3. **Ver logs de Gunicorn**
   ```bash
   sudo journalctl -u campuscare -f
   ```

### Backup

1. **Backup de base de datos**
   ```bash
   pg_dump -h localhost -U campuscare campuscare > backup_$(date +%Y%m%d).sql
   ```

2. **Backup de archivos**
   ```bash
   tar -czf campuscare_backup_$(date +%Y%m%d).tar.gz /home/amp/instances/campuscare/
   ```

### Actualizaciones

1. **Actualizar código**
   ```bash
   cd /home/amp/instances/campuscare
   git pull origin main
   source venv/bin/activate
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py collectstatic --noinput
   sudo systemctl restart campuscare
   ```

### Troubleshooting

**Problemas comunes:**

1. **Error 502 Bad Gateway**
   ```bash
   # Verificar que Gunicorn esté ejecutándose
   sudo systemctl status campuscare
   
   # Verificar logs
   sudo journalctl -u campuscare -n 50
   ```

2. **Error de permisos en archivos estáticos**
   ```bash
   sudo chown -R amp:amp /home/amp/instances/campuscare/staticfiles/
   sudo chmod -R 755 /home/amp/instances/campuscare/staticfiles/
   ```

3. **Error de conexión a base de datos**
   ```bash
   # Verificar que PostgreSQL esté ejecutándose
   sudo systemctl status postgresql
   
   # Probar conexión
   psql -h localhost -U campuscare -d campuscare
   ```

## Optimización de Rendimiento

### Configuración de Gunicorn

```python
# gunicorn.conf.py optimizado
bind = "127.0.0.1:8000"
workers = (2 * CPU_CORES) + 1
worker_class = "sync"
worker_connections = 1000
timeout = 120
keepalive = 2
max_requests = 1000
max_requests_jitter = 100
preload_app = True
worker_tmp_dir = "/dev/shm"
```

### Configuración de Nginx

```nginx
# Optimizaciones adicionales
gzip on;
gzip_vary on;
gzip_min_length 1024;
gzip_comp_level 6;
gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;

# Cache de archivos estáticos
location /static/ {
    alias /home/amp/instances/campuscare/staticfiles/;
    expires 1y;
    add_header Cache-Control "public, immutable";
    access_log off;
}

# Compresión de respuestas
proxy_set_header Accept-Encoding gzip;
```

### Configuración de PostgreSQL

```sql
-- Optimizaciones en postgresql.conf
shared_buffers = 256MB
effective_cache_size = 1GB
maintenance_work_mem = 64MB
checkpoint_completion_target = 0.9
wal_buffers = 16MB
default_statistics_target = 100
random_page_cost = 1.1
effective_io_concurrency = 200
```

## Seguridad

### Configuración de Firewall

```bash
# Configurar UFW
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### Configuración de Fail2ban

```bash
# Instalar Fail2ban
sudo apt install fail2ban

# Configurar
sudo nano /etc/fail2ban/jail.local
```

```ini
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 3

[sshd]
enabled = true

[nginx-http-auth]
enabled = true
```

### Backup Automatizado

```bash
# Crear script de backup
nano /home/amp/backup_campuscare.sh
```

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/home/amp/backups"
APP_DIR="/home/amp/instances/campuscare"

# Crear directorio de backup
mkdir -p $BACKUP_DIR

# Backup de base de datos
pg_dump -h localhost -U campuscare campuscare > $BACKUP_DIR/db_backup_$DATE.sql

# Backup de archivos
tar -czf $BACKUP_DIR/files_backup_$DATE.tar.gz -C $APP_DIR media logs

# Limpiar backups antiguos (mantener últimos 7 días)
find $BACKUP_DIR -name "*.sql" -mtime +7 -delete
find $BACKUP_DIR -name "*.tar.gz" -mtime +7 -delete
```

```bash
# Agregar a crontab
crontab -e
```

```bash
# Backup diario a las 2 AM
0 2 * * * /home/amp/backup_campuscare.sh
```


