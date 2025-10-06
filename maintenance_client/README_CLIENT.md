# Cliente de Monitoreo CampusCare

Cliente de monitoreo para CampusCare que envía reportes automáticos del estado del sistema a la API del servidor.

## Características

- **Monitoreo Automático**: Envía reportes periódicos del estado del sistema
- **Detección de Veyon**: Detecta si Veyon está instalado y ejecutándose
- **Wake-on-LAN**: Detecta soporte para Wake-on-LAN
- **Métricas del Sistema**: CPU, memoria, disco, red y latencia
- **Configuración Flexible**: Archivo JSON para personalizar comportamiento
- **Escaneo de Red**: Integración con WakeMeOnLan para descubrir dispositivos

## Flujo de Configuración

### 1. Escaneo Inicial (Una sola vez por el administrador)

El administrador debe ejecutar el escáner para descubrir todos los dispositivos:

```bash
# Escanear red completa y enviar al servidor
python network_scanner.py --range 192.168.50.1-192.168.50.254 --send-server
```

Esto enviará todos los dispositivos encontrados al servidor **sin mapeo físico**.

### 2. Mapeo Manual (Una sola vez por el administrador)

El administrador debe mapear físicamente cada dispositivo:

1. Acceder al panel admin: `http://192.168.50.10:8000/admin/`
2. Ir a **Maintenance** > **Physical Mappings**
3. Crear mapeo para cada dispositivo:
   - **MAC Address**: `00-D8-61-CB-82-61`
   - **Physical Position**: `1`
   - **Device Name**: `PC-LAB01`
   - **Room**: `Sala Computación`

### 3. Instalación del Cliente (En cada PC)

```bash
# Crear directorio del cliente
mkdir C:\CampusCareClient

# Copiar archivos
copy monitor_client.py C:\CampusCareClient\
copy config.json C:\CampusCareClient\
copy network_scanner.py C:\CampusCareClient\
copy scanner_config.json C:\CampusCareClient\
copy WakeMeOnLAN.exe C:\CampusCareClient\
```

### 4. Configurar por PC

Editar `config.json` en cada PC (solo necesita la MAC address, la posición se obtiene del mapeo):

```json
{
  "device_name": "PC-LAB01",
  "server_url": "http://192.168.50.10:8000/api/maintenance/report/",
  "interval_minutes": 15,
  "room_name": "Sala Computación",
  "mac_address": "00-D8-61-CB-82-61"
}
```

### 5. Ejecutar Cliente

```bash
cd C:\CampusCareClient
python monitor_client.py
```

## Instalación

### Requisitos

- Python 3.7 o superior
- Librerías: `requests`, `psutil`
- WakeMeOnLAN.exe (para escaneo de red)

### Instalación de Dependencias

```bash
pip install requests psutil
```

## Configuración de Escaneo

### Escáner de Red

```bash
# Escanear red completa
python network_scanner.py --range 192.168.50.1-192.168.50.254

# Escanear y mapear interactivamente (modo manual)
python network_scanner.py --interactive --room "Sala Computación"

# Enviar resultados al servidor (para mapeo posterior)
python network_scanner.py --send-server --room "Sala Computación"
```

### Configuración del Escáner

Editar `scanner_config.json`:

```json
{
    "wakemeonlan_path": "C:\\CampusCareClient\\WakeMeOnLAN.exe",
    "server_url": "http://192.168.50.10:8000/api/maintenance/",
    "ip_range_from": "192.168.50.1",
    "ip_range_to": "192.168.50.254",
    "veyon_port": 11100,
    "scan_timeout": 300
}
```

## Uso

### Monitor de Sistema

```bash
# Ejecutar monitor continuo
python monitor_client.py

# Ejecutar una sola vez para pruebas
python monitor_client.py --test

# Usar archivo de configuración personalizado
python monitor_client.py --config mi_config.json
```

### Escáner de Red

```bash
# Escanear red y enviar a CampusCare
python network_scanner.py

# Escanear rango específico
python network_scanner.py --range 192.168.50.1-192.168.50.254

# Escanear sala específica
python network_scanner.py --room "Laboratorio A"
```

## Configuración Avanzada

### Variables de Configuración

#### `config.json` (Monitor Client)
- `device_name`: Nombre único del dispositivo
- `server_url`: URL de la API de CampusCare
- `interval_minutes`: Intervalo entre reportes (minutos)
- `room_name`: Nombre de la sala
- `mac_address`: Dirección MAC (para mapeo automático)

#### `scanner_config.json` (Network Scanner)
- `wakemeonlan_path`: Ruta a WakeMeOnLAN.exe
- `server_url`: URL base de la API
- `ip_range_from`: IP inicial del rango
- `ip_range_to`: IP final del rango
- `veyon_port`: Puerto de Veyon (por defecto 11100)
- `scan_timeout`: Timeout del escaneo en segundos

### Mapeo Físico

El mapeo físico se hace **manualmente** por el administrador:

1. **Escaneo inicial**: Descubre dispositivos y los envía al servidor
2. **Mapeo manual**: El admin asigna posiciones físicas (1-16) por MAC address
3. **Monitoreo automático**: Los clientes usan el mapeo para reportar su posición

## Integración con Veyon

El cliente detecta automáticamente si Veyon está instalado:

- **Puerto 11100**: Verifica si el puerto de Veyon está abierto
- **Servicios Windows**: Verifica servicios VeyonService/VeyonWorker
- **Estado en Reportes**: Incluye estado de Veyon en los reportes

## Integración con WakeMeOnLAN

### Funcionalidades

- **Escaneo de Red**: Descubre todos los dispositivos en la red
- **Detección de MAC**: Obtiene direcciones MAC únicas
- **Wake-on-LAN**: Detecta soporte para WoL
- **Mapeo Físico**: Permite mapeo manual por parte del admin

### Comandos WakeMeOnLAN Utilizados

```bash
# Escaneo básico
WakeMeOnLAN.exe /scan /scomma output.csv

# Escaneo con rango específico
WakeMeOnLAN.exe /scan /scomma output.csv /UseIPAddressesRange 1 /IPAddressFrom 192.168.1.1 /IPAddressTo 192.168.1.254

# Wake up dispositivo específico
WakeMeOnLAN.exe /wakeup 192.168.1.100

# Wake up múltiples dispositivos
WakeMeOnLAN.exe /wakeupmulti 192.168.1.100 192.168.1.101 192.168.1.102
```

## Automatización

### Windows (Servicio)

```bash
# Usando NSSM
nssm install CampusCareMonitor "C:\Python39\python.exe" "C:\CampusCareClient\monitor_client.py"
nssm start CampusCareMonitor
```

### Windows (Startup)

Agregar al registro:
```
HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run
Valor: CampusCareMonitor
Datos: C:\Python39\python.exe C:\CampusCareClient\monitor_client.py
```

## Monitoreo y Logs

### Logs del Cliente

Los logs se muestran en consola con formato:
```
[14:30:15] Reporte enviado exitosamente - Estado: green
[14:30:15] Estado del sistema:
  Estado: green
  CPU: 25.5%
  Memoria: 60.2%
  Disco: 45.8%
  Ping: 12ms
  Red: Estable
  Veyon: Sí
```

### Verificación de Estado

```bash
# Probar conexión con el servidor
python monitor_client.py --test

# Verificar configuración
python -c "import json; print(json.load(open('config.json')))"
```

## Solución de Problemas

### Verificar Conectividad

```bash
ping 192.168.50.10
telnet 192.168.50.10 8000
```

### Verificar Mapeo Físico

1. Ir al admin panel: `http://192.168.50.10:8000/admin/`
2. Verificar que exista el mapeo físico para la MAC address
3. Si no existe, crearlo manualmente

### Problemas Comunes

1. **Error de conexión**:
   - Verificar URL del servidor en `config.json`
   - Verificar que el servidor esté ejecutándose
   - Verificar conectividad de red

2. **WakeMeOnLAN no encontrado**:
   - Verificar que `WakeMeOnLAN.exe` esté en el directorio
   - Actualizar ruta en `scanner_config.json`

3. **Veyon no detectado**:
   - Verificar que Veyon esté instalado
   - Verificar que el servicio esté ejecutándose
   - Verificar puerto 11100

4. **Posición física no asignada**:
   - El admin debe crear el mapeo físico en el panel admin
   - Verificar que la MAC address esté correctamente mapeada

### Debug

```bash
# Ejecutar con debug
python monitor_client.py --test --config debug_config.json

# Verificar estado de servicios
sc query VeyonService
sc query VeyonWorker

# Probar conectividad
ping 192.168.50.10
telnet 192.168.50.10 8000
```

## API Endpoints

### Reportes de Dispositivos

```http
POST /api/maintenance/report/
Content-Type: application/json

{
  "device_name": "PC-LAB01",
  "ip_address": "192.168.1.100",
  "mac_address": "00:D8:61:CB:82:2E",
  "room_name": "Sala Computación",
  "device_type": "pc",
  "status": "green",
  "ping": 12,
  "cpu_usage": 25.5,
  "memory_usage": 60.2,
  "disk_status": "OK",
  "network_status": "Estable",
  "has_veyon": true,
  "has_wake_on_lan": true,
  "metadata": {
    "platform": "Windows",
    "uptime": 3600
  }
}
```

### Escaneo de Red

```http
POST /api/maintenance/network_scan/
Content-Type: application/json

{
  "room_name": "Sala Computación",
  "devices": [
    {
      "ip_address": "192.168.1.100",
      "mac_address": "00:D8:61:CB:82:2E",
      "computer_name": "PC-LAB01",
      "status": "online",
      "detected_at": "2024-01-15T14:30:00"
    }
  ],
  "scan_timestamp": "2024-01-15T14:30:00"
}
```

## Seguridad

- **Autenticación**: El cliente debe estar en la misma red que el servidor
- **HTTPS**: Usar HTTPS en producción para reportes seguros
- **Firewall**: Configurar reglas para permitir tráfico del cliente
- **Permisos**: El cliente requiere permisos mínimos del sistema

## Licencia

Este proyecto está bajo la Licencia MIT. Ver `LICENSE` para más detalles.