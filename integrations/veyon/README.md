# Integración con Veyon Original

Este directorio contiene la integración con el proyecto oficial de [Veyon](https://github.com/veyon/veyon).

## Estructura

```
integrations/veyon/
├── README.md                    # Este archivo
├── scripts/                     # Scripts adaptados para Veyon original
│   ├── campuscare-veyon.py     # Script principal de integración
│   ├── physical-mapping.py     # Mapeo físico adaptado
│   ├── network-scanner.py      # Escáner de red adaptado
│   └── diagnostics.py          # Diagnósticos adaptados
├── patches/                     # Parches para Veyon
│   ├── campuscare-integration.patch
│   └── api-extensions.patch
└── docs/                       # Documentación de integración
    ├── INSTALLATION.md
    ├── API_EXTENSIONS.md
    └── CONTRIBUTING.md
```

## Características

- **Compatibilidad total** con Veyon 4.9.7+
- **Scripts adaptados** para la API oficial de Veyon
- **Mapeo físico automático** usando la API de Veyon
- **Diagnósticos integrados** con el sistema de CampusCare
- **Sincronización** con actualizaciones de Veyon

## Instalación

1. Clonar Veyon original:
```bash
git clone https://github.com/veyon/veyon.git
cd veyon
```

2. Aplicar parches de CampusCare:
```bash
git apply ../integrations/veyon/patches/campuscare-integration.patch
```

3. Compilar Veyon con extensiones:
```bash
mkdir build && cd build
cmake .. -DWITH_CAMPUSCARE=ON
make -j4
```

## Uso

```bash
# Ejecutar integración completa
python integrations/veyon/scripts/campuscare-veyon.py

# Mapeo físico
python integrations/veyon/scripts/physical-mapping.py --room "Sala 101"

# Escaneo de red
python integrations/veyon/scripts/network-scanner.py --range "192.168.1.0/24"
```

## Contribución

Para contribuir mejoras a Veyon:

1. Hacer cambios en `integrations/veyon/`
2. Crear pull request a nuestro fork: `JackStar6677-1/veyon`
3. Si es apropiado, crear pull request al proyecto original

## Licencia

Esta integración respeta la licencia GPL-2.0 de Veyon.
