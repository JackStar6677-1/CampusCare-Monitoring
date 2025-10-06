# CampusCare Makefile
# Comandos para desarrollo y producción

.PHONY: help install dev prod test migrate collectstatic createsuperuser docker-build docker-run docker-logs docker-stop docker-clean setup backup restore deploy status health check-requirements install-test run-tests clean-logs monitor

help: ## Mostrar ayuda
	@echo "CampusCare - Comandos disponibles:"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Instalación y configuración
install: ## Instalar dependencias
	pip install -r requirements.txt

install-test: ## Instalar dependencias de testing
	pip install -r requirements-test.txt

check-requirements: ## Verificar requisitos del sistema
	python scripts/setup_production.py

setup: ## Configuración inicial completa
	python setup.py
	python manage.py migrate
	python manage.py collectstatic --noinput
	@echo "Configuración inicial completada"

setup-team: ## Configurar para el equipo de desarrollo
	python scripts/configure_oauth.py
	@echo "Configuración del equipo completada"

# Desarrollo
dev: ## Ejecutar en modo desarrollo
	python manage.py runserver

dev-debug: ## Ejecutar en modo desarrollo con debug
	DEBUG=True python manage.py runserver

# Producción
prod: ## Ejecutar en modo producción
	python manage.py runserver 0.0.0.0:8000

prod-setup: ## Configurar para producción
	python scripts/setup_production.py

# Base de datos
migrate: ## Aplicar migraciones
	python manage.py migrate

migrate-fake: ## Aplicar migraciones (fake)
	python manage.py migrate --fake

makemigrations: ## Crear migraciones
	python manage.py makemigrations

# Archivos estáticos
collectstatic: ## Recopilar archivos estáticos
	python manage.py collectstatic --noinput

collectstatic-clear: ## Limpiar y recopilar archivos estáticos
	python manage.py collectstatic --clear --noinput

# Usuarios
createsuperuser: ## Crear superusuario
	python manage.py createsuperuser

# Testing
test: ## Ejecutar tests básicos
	python manage.py test

run-tests: ## Ejecutar tests completos
	pytest tests/ -v

test-coverage: ## Ejecutar tests con cobertura
	pytest tests/ --cov=apps --cov-report=html

# Docker
docker-build: ## Construir imagen Docker
	docker-compose build

docker-run: ## Ejecutar con Docker
	docker-compose up -d

docker-logs: ## Ver logs de Docker
	docker-compose logs -f

docker-stop: ## Detener contenedores
	docker-compose down

docker-clean: ## Limpiar contenedores e imágenes
	docker-compose down --rmi all --volumes --remove-orphans

docker-shell: ## Acceder al shell del contenedor
	docker-compose exec web bash

# Backup y restauración
backup: ## Crear backup de base de datos
	python scripts/backup_database.py

backup-list: ## Listar backups disponibles
	@ls -la backups/

restore: ## Restaurar base de datos
	@echo "Restaurar desde backup más reciente..."
	@ls -t backups/*.sql* | head -1 | xargs -I {} python manage.py dbshell < {}

# Monitoreo
monitor: ## Ejecutar monitoreo del sistema
	python scripts/monitor_system.py

health: ## Verificar salud del sistema
	curl -f http://localhost:8000/api/maintenance/health/ || echo "Sistema no disponible"

status: ## Ver estado del sistema
	@echo "Estado del sistema:"
	@python scripts/monitor_system.py

# Limpieza
clean-logs: ## Limpiar logs antiguos
	find logs/ -name "*.log" -mtime +30 -delete
	@echo "Logs antiguos eliminados"

clean-static: ## Limpiar archivos estáticos
	rm -rf staticfiles/*
	@echo "Archivos estáticos limpiados"

clean-pyc: ## Limpiar archivos .pyc
	find . -name "*.pyc" -delete
	find . -name "__pycache__" -type d -exec rm -rf {} +
	@echo "Archivos .pyc eliminados"

clean-all: clean-logs clean-static clean-pyc ## Limpiar todo

# Despliegue
deploy: ## Desplegar en producción
	@echo "Desplegando en producción..."
	docker-compose -f docker-compose.prod.yml up -d --build

deploy-check: ## Verificar despliegue
	@echo "Verificando despliegue..."
	@curl -f http://localhost:8000/api/maintenance/health/ && echo "Despliegue exitoso" || echo "Error en despliegue"

# Desarrollo avanzado
shell: ## Abrir shell de Django
	python manage.py shell

dbshell: ## Abrir shell de base de datos
	python manage.py dbshell

check: ## Verificar configuración
	python manage.py check

check-deploy: ## Verificar configuración para despliegue
	python manage.py check --deploy

# Utilidades
generate-icons: ## Generar iconos PWA
	python scripts/generate_icons.py

update-requirements: ## Actualizar requirements.txt
	pip freeze > requirements.txt

# Ayuda específica
help-dev: ## Ayuda para desarrollo
	@echo "Comandos de desarrollo:"
	@echo "  make dev          - Ejecutar servidor de desarrollo"
	@echo "  make test         - Ejecutar tests"
	@echo "  make migrate      - Aplicar migraciones"
	@echo "  make shell        - Abrir shell de Django"

help-prod: ## Ayuda para producción
	@echo "Comandos de producción:"
	@echo "  make prod-setup   - Configurar para producción"
	@echo "  make prod         - Ejecutar en producción"
	@echo "  make backup       - Crear backup"
	@echo "  make monitor      - Monitorear sistema"

help-docker: ## Ayuda para Docker
	@echo "Comandos de Docker:"
	@echo "  make docker-build - Construir imagen"
	@echo "  make docker-run   - Ejecutar contenedores"
	@echo "  make docker-logs  - Ver logs"
	@echo "  make docker-stop  - Detener contenedores"

# Integración Veyon
veyon-fork: ## Crear fork de Veyon
	gh repo fork veyon/veyon --clone=false
	@echo "Fork de Veyon creado: https://github.com/JackStar6677-1/veyon"

veyon-sync: ## Sincronizar con Veyon
	python integrations/veyon/scripts/campuscare-veyon.py --sync-to-campuscare

veyon-mapping: ## Mapeo físico con Veyon
	python integrations/veyon/scripts/campuscare-veyon.py --physical-mapping --room $(ROOM)

veyon-setup: ## Configurar integración Veyon
	python integrations/veyon/scripts/campuscare-veyon.py

help-veyon: ## Ayuda para Veyon
	@echo "Comandos de Veyon:"
	@echo "  make veyon-fork    - Crear fork de Veyon"
	@echo "  make veyon-sync    - Sincronizar con Veyon"
	@echo "  make veyon-mapping - Mapeo físico (usar ROOM=nombre)"
	@echo "  make veyon-setup   - Configurar integración"