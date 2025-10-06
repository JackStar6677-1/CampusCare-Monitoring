# Integración con Veyon

## ¿Qué es Veyon?

[Veyon](https://github.com/veyon/veyon/) es un software libre y de código abierto para monitoreo y control de computadoras multiplataforma. Veyon te ayuda en la enseñanza en entornos de aprendizaje digital, realizar entrenamientos virtuales o brindar soporte remoto.

## Características de Veyon

- **Vista general**: monitorear todas las computadoras en una o múltiples ubicaciones o aulas
- **Acceso remoto**: ver o controlar computadoras para observar y apoyar a los usuarios
- **Demo**: transmitir la pantalla del profesor en tiempo real (pantalla completa/ventana)
- **Bloqueo de pantalla**: llamar la atención a lo que importa ahora
- **Comunicación**: enviar mensajes de texto a los estudiantes
- **Iniciar y terminar lecciones**: iniciar y cerrar sesión de usuarios todos a la vez
- **Capturas de pantalla**: registrar el progreso del aprendizaje y documentar infracciones
- **Programas y sitios web**: lanzar programas y abrir URLs de sitios web remotamente
- **Material de enseñanza**: distribuir y abrir documentos, imágenes y videos fácilmente
- **Administración**: encender/apagar y reiniciar computadoras remotamente

## Integración con CampusCare

CampusCare se integra con Veyon para proporcionar:

### 1. Mapeo Físico Automático
- Escaneo automático de la red para detectar PCs con Veyon
- Mapeo de posiciones físicas basado en direcciones MAC
- Sincronización automática con la configuración de Veyon

### 2. Monitoreo Inteligente
- Detección automática del estado de Veyon en cada PC
- Métricas de rendimiento del sistema
- Alertas automáticas por problemas de conectividad

### 3. Gestión Centralizada
- Configuración unificada desde CampusCare
- Backup y restauración de configuraciones
- Reportes de estado de la infraestructura

## Scripts de Integración

### Escaneo de Red
```bash
# Escanear red y detectar PCs con Veyon
python scripts/network_scanner.py --room "Sala 101" --ip-range "192.168.1.1-254"
```

### Mapeo Físico
```bash
# Mapear posiciones físicas de PCs
python scripts/principales/MAPEO_FISICO_ADMIN.py
```

### Diagnóstico de Problemas
```bash
# Diagnosticar problemas específicos
python scripts/diagnosticos/diagnostico_veyon.py
```

## Configuración Requerida

### En el Servidor (CampusCare)
1. Instalar Veyon Master
2. Configurar claves de autenticación
3. Configurar red y puertos

### En los PCs Cliente
1. Instalar Veyon Worker
2. Configurar con clave pública
3. Verificar conectividad de red

## Puertos Necesarios

- **11100**: Puerto principal de Veyon
- **11200**: Puerto VNC
- **11300**: Puerto Feature Worker Manager
- **11400**: Puerto Demo Server

## Solución de Problemas Comunes

### PC no aparece en Veyon
1. Verificar que Veyon Worker esté ejecutándose
2. Comprobar configuración de claves
3. Verificar conectividad de red
4. Revisar logs de Veyon

### Problemas de Conectividad
1. Verificar firewall
2. Comprobar configuración de red
3. Verificar que los puertos estén abiertos
4. Revisar configuración de claves

## Recursos Adicionales

- [Documentación oficial de Veyon](https://docs.veyon.io/)
- [Manual del administrador](https://docs.veyon.io/en/latest/admin/index.html)
- [Manual del usuario](https://docs.veyon.io/en/latest/user/index.html)
- [Repositorio oficial](https://github.com/veyon/veyon/)

## Licencia

Veyon está licenciado bajo GPL-2.0. CampusCare respeta esta licencia y proporciona integración compatible.
