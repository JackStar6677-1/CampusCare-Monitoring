#!/bin/bash
# Script de inicio para CampusCare

set -e

echo "Iniciando CampusCare..."

# Esperar a que la base de datos esté lista
if [ "$DATABASE_URL" != "sqlite:///db.sqlite3" ]; then
    echo "Esperando a que la base de datos esté lista..."
    python manage.py wait_for_db
fi

# Ejecutar migraciones
echo "Ejecutando migraciones..."
python manage.py migrate

# Crear superusuario si no existe
echo "Verificando superusuario..."
python manage.py shell << EOF
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@campuscare.com', 'admin123')
    print('Superusuario creado: admin/admin123')
else:
    print('Superusuario ya existe')
EOF

# Recopilar archivos estáticos en producción
if [ "$DEBUG" = "False" ]; then
    echo "Recopilando archivos estáticos..."
    python manage.py collectstatic --noinput
fi

# Iniciar servidor
if [ "$DEBUG" = "True" ]; then
    echo "Iniciando servidor de desarrollo..."
    python manage.py runserver 0.0.0.0:8000
else
    echo "Iniciando servidor de producción con Gunicorn..."
    gunicorn campuscare.wsgi:application \
        --bind 0.0.0.0:8000 \
        --workers 3 \
        --timeout 120 \
        --access-logfile - \
        --error-logfile - \
        --log-level info
fi


