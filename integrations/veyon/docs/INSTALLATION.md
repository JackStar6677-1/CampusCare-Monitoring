# Instalación de Integración CampusCare-Veyon

Esta guía explica cómo instalar y configurar la integración entre CampusCare y Veyon.

## Requisitos Previos

- Veyon 4.9.7 o superior
- CampusCare funcionando
- Python 3.8+
- Git

## Opción 1: Instalación desde Fork

### 1. Clonar nuestro fork de Veyon

```bash
git clone https://github.com/JackStar6677-1/veyon.git
cd veyon
```

### 2. Aplicar parches de CampusCare

```bash
# Desde el directorio de CampusCare
git apply integrations/veyon/patches/campuscare-integration.patch
```

### 3. Compilar Veyon con integración

```bash
mkdir build && cd build
cmake .. -DWITH_CAMPUSCARE=ON -DCMAKE_INSTALL_PREFIX=/usr/local
make -j4
sudo make install
```

## Opción 2: Instalación Manual

### 1. Instalar Veyon original

```bash
# Ubuntu/Debian
sudo add-apt-repository ppa:veyon/stable
sudo apt update
sudo apt install veyon

# O compilar desde fuente
git clone https://github.com/veyon/veyon.git
cd veyon
mkdir build && cd build
cmake ..
make -j4
sudo make install
```

### 2. Instalar scripts de integración

```bash
# Copiar scripts
sudo cp integrations/veyon/scripts/* /usr/local/bin/
sudo chmod +x /usr/local/bin/campuscare-veyon.py

# Crear directorio de configuración
sudo mkdir -p /etc/campuscare-veyon
sudo cp integrations/veyon/config/* /etc/campuscare-veyon/
```

## Configuración

### 1. Configurar Veyon

```bash
# Ejecutar configurador de Veyon
veyon-configurator

# Configurar:
# - Claves de autenticación
# - Red y puertos
# - Computadoras
```

### 2. Configurar integración

```bash
# Editar configuración
sudo nano /etc/campuscare-veyon/integration.json
```

```json
{
  "veyon": {
    "master_port": 11100,
    "worker_port": 11200,
    "demo_port": 11300,
    "feature_port": 11400
  },
  "campuscare": {
    "api_url": "http://localhost:8000/api",
    "auth_token": "tu-token-aqui"
  },
  "network": {
    "scan_range": "192.168.1.0/24",
    "timeout": 5
  }
}
```

### 3. Configurar CampusCare

```bash
# En CampusCare, configurar variables de entorno
export VEYON_INTEGRATION_ENABLED=true
export VEYON_MASTER_HOST=localhost
export VEYON_MASTER_PORT=11100
```

## Uso

### Sincronización Básica

```bash
# Sincronizar Veyon -> CampusCare
campuscare-veyon.py --sync-to-campuscare

# Sincronizar CampusCare -> Veyon
campuscare-veyon.py --sync-to-veyon
```

### Mapeo Físico

```bash
# Mapear sala específica
campuscare-veyon.py --physical-mapping --room "Sala 101"
```

### Modo Interactivo

```bash
campuscare-veyon.py
```

## Verificación

### 1. Verificar Veyon

```bash
# Verificar que Veyon esté funcionando
veyon-master --list-computers
```

### 2. Verificar Integración

```bash
# Verificar sincronización
campuscare-veyon.py --sync-to-campuscare
echo $?  # Debe retornar 0
```

### 3. Verificar CampusCare

```bash
# Verificar API de CampusCare
curl http://localhost:8000/api/maintenance/health/
```

## Solución de Problemas

### Error: "veyon-cli not found"

```bash
# Verificar instalación de Veyon
which veyon-cli
# Si no está, reinstalar Veyon
```

### Error: "CampusCare API not accessible"

```bash
# Verificar que CampusCare esté ejecutándose
curl http://localhost:8000/api/maintenance/health/

# Verificar configuración
cat /etc/campuscare-veyon/integration.json
```

### Error: "Permission denied"

```bash
# Verificar permisos
sudo chmod +x /usr/local/bin/campuscare-veyon.py
sudo chown root:root /usr/local/bin/campuscare-veyon.py
```

## Actualizaciones

### Actualizar Veyon

```bash
cd veyon
git pull origin main
mkdir build && cd build
cmake ..
make -j4
sudo make install
```

### Actualizar Integración

```bash
cd CampusCare-Monitoring
git pull origin veyon-integration
sudo cp integrations/veyon/scripts/* /usr/local/bin/
```

## Contribución

Para contribuir mejoras:

1. Hacer cambios en `integrations/veyon/`
2. Crear pull request a `JackStar6677-1/veyon`
3. Si es apropiado, crear pull request al proyecto original

## Licencia

Esta integración respeta la licencia GPL-2.0 de Veyon.
