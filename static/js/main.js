/**
 * CampusCare - JavaScript principal
 * Sistema de recorridos virtuales y mantenimiento inteligente
 */

// Configuración global
const API_BASE_URL = '/api';
const TOURS_API_URL = `${API_BASE_URL}/tours`;
const MAINTENANCE_API_URL = `${API_BASE_URL}/maintenance`;

// Configuración de Axios
axios.defaults.xsrfCookieName = 'csrftoken';
axios.defaults.xsrfHeaderName = 'X-CSRFToken';

// Variables globales
let currentTour = null;
let currentSlideIndex = 0;
let deferredPrompt = null;

// Inicialización
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupServiceWorker();
    setupInstallPrompt();
    setupNotifications();
});

/**
 * Inicialización de la aplicación
 */
function initializeApp() {
    console.log('CampusCare iniciado');
    
    // Configurar interceptores de Axios
    setupAxiosInterceptors();
    
    // Cargar datos iniciales si estamos en el dashboard
    if (window.location.pathname === '/' || window.location.pathname.includes('dashboard')) {
        loadInitialData();
    }
}

/**
 * Configurar interceptores de Axios
 */
function setupAxiosInterceptors() {
    // Interceptor de respuesta para manejar errores
    axios.interceptors.response.use(
        response => response,
        error => {
            console.error('Error de API:', error);
            
            if (error.response && error.response.status === 401) {
                // Usuario no autenticado
                window.location.href = '/login/';
            } else if (error.response && error.response.status === 403) {
                // Sin permisos
                showNotification('No tienes permisos para realizar esta acción', 'error');
            } else if (error.response && error.response.status >= 500) {
                // Error del servidor
                showNotification('Error del servidor. Inténtalo más tarde.', 'error');
            }
            
            return Promise.reject(error);
        }
    );
}

/**
 * Cargar datos iniciales
 */
function loadInitialData() {
    // Esta función se llama desde el template del dashboard
    console.log('Datos iniciales cargados');
}

/**
 * Configurar Service Worker
 */
function setupServiceWorker() {
    if ('serviceWorker' in navigator) {
        window.addEventListener('load', () => {
            navigator.serviceWorker.register('/static/js/sw.js')
                .then(registration => {
                    console.log('Service Worker registrado:', registration);
                })
                .catch(error => {
                    console.error('Error al registrar Service Worker:', error);
                });
        });
    }
}

/**
 * Configurar prompt de instalación PWA
 */
function setupInstallPrompt() {
    window.addEventListener('beforeinstallprompt', (e) => {
        e.preventDefault();
        deferredPrompt = e;
        
        // Mostrar botón de instalación
        showInstallPrompt();
    });
}

/**
 * Mostrar prompt de instalación
 */
function showInstallPrompt() {
    const installPrompt = document.createElement('div');
    installPrompt.className = 'install-prompt';
    installPrompt.innerHTML = `
        <span>Instalar CampusCare</span>
        <button onclick="installApp()">Instalar</button>
        <button onclick="hideInstallPrompt()">×</button>
    `;
    
    document.body.appendChild(installPrompt);
    installPrompt.style.display = 'block';
}

/**
 * Instalar aplicación
 */
function installApp() {
    if (deferredPrompt) {
        deferredPrompt.prompt();
        deferredPrompt.userChoice.then((choiceResult) => {
            if (choiceResult.outcome === 'accepted') {
                console.log('Usuario aceptó la instalación');
            }
            deferredPrompt = null;
            hideInstallPrompt();
        });
    }
}

/**
 * Ocultar prompt de instalación
 */
function hideInstallPrompt() {
    const installPrompt = document.querySelector('.install-prompt');
    if (installPrompt) {
        installPrompt.remove();
    }
}

/**
 * Configurar notificaciones
 */
function setupNotifications() {
    if ('Notification' in window) {
        if (Notification.permission === 'default') {
            Notification.requestPermission().then(permission => {
                console.log('Permiso de notificaciones:', permission);
            });
        }
    }
}

/**
 * Mostrar notificación
 */
function showNotification(message, type = 'info') {
    // Crear elemento de notificación
    const notification = document.createElement('div');
    notification.className = 'notification';
    
    const icon = type === 'error' ? '⚠️' : type === 'success' ? '✅' : 'ℹ️';
    notification.innerHTML = `
        <div class="d-flex align-items-center">
            <span class="me-2">${icon}</span>
            <span>${message}</span>
            <button class="btn-close ms-auto" onclick="hideNotification(this)"></button>
        </div>
    `;
    
    document.body.appendChild(notification);
    notification.classList.add('show');
    
    // Auto-ocultar después de 5 segundos
    setTimeout(() => {
        hideNotification(notification.querySelector('.btn-close'));
    }, 5000);
}

/**
 * Ocultar notificación
 */
function hideNotification(button) {
    const notification = button.closest('.notification');
    notification.classList.remove('show');
    setTimeout(() => {
        notification.remove();
    }, 300);
}

/**
 * Cargar lista de tours
 */
function loadToursList() {
    const container = document.getElementById('tours-list');
    if (!container) return;
    
    container.innerHTML = '<div class="text-center"><div class="spinner-border" role="status"><span class="visually-hidden">Cargando...</span></div></div>';
    
    axios.get(TOURS_API_URL)
        .then(response => {
            const tours = response.data;
            displayToursList(tours, container);
        })
        .catch(error => {
            console.error('Error loading tours:', error);
            container.innerHTML = '<p class="text-danger">Error al cargar los recorridos</p>';
        });
}

/**
 * Mostrar lista de tours
 */
function displayToursList(tours, container) {
    if (tours.length === 0) {
        container.innerHTML = '<p class="text-muted">No hay recorridos disponibles</p>';
        return;
    }
    
    let html = '<div class="row">';
    
    tours.forEach(tour => {
        html += `
            <div class="col-md-6 col-lg-4 mb-3">
                <div class="card">
                    ${tour.thumbnail ? `<img src="${tour.thumbnail}" class="card-img-top" alt="${tour.title}">` : ''}
                    <div class="card-body">
                        <h6 class="card-title">${tour.title}</h6>
                        <p class="card-text small text-muted">${tour.description}</p>
                        <div class="d-flex justify-content-between align-items-center">
                            <small class="text-muted">${tour.slides_count} diapositivas</small>
                            <button class="btn btn-sm btn-primary" onclick="startTour(${tour.id})">
                                <i class="bi bi-play"></i> Iniciar
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        `;
    });
    
    html += '</div>';
    container.innerHTML = html;
}

/**
 * Iniciar tour
 */
function startTour(tourId) {
    axios.get(`${TOURS_API_URL}/${tourId}/slides/`)
        .then(response => {
            const data = response.data;
            currentTour = data.tour;
            currentSlideIndex = 0;
            showTourModal(data);
        })
        .catch(error => {
            console.error('Error loading tour:', error);
            showNotification('Error al cargar el recorrido', 'error');
        });
}

/**
 * Mostrar modal de tour
 */
function showTourModal(tourData) {
    const modalHtml = `
        <div class="modal fade" id="tourModal" tabindex="-1" data-bs-backdrop="static">
            <div class="modal-dialog modal-xl">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">${tourData.tour.title}</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body p-0">
                        <div class="tour-image-container">
                            <img id="tourImage" src="" class="tour-image" alt="Diapositiva del tour">
                            <div id="hotspotsContainer"></div>
                        </div>
                    </div>
                    <div class="modal-footer">
                        <div class="tour-navigation">
                            <button class="btn btn-outline-primary" onclick="previousSlide()" id="prevBtn">
                                <i class="bi bi-chevron-left"></i> Anterior
                            </button>
                            <span class="mx-3" id="slideCounter">1 / ${tourData.slides.length}</span>
                            <button class="btn btn-outline-primary" onclick="nextSlide()" id="nextBtn">
                                Siguiente <i class="bi bi-chevron-right"></i>
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Remover modal existente si existe
    const existingModal = document.getElementById('tourModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    // Agregar nuevo modal
    document.body.insertAdjacentHTML('beforeend', modalHtml);
    
    // Mostrar modal
    const modal = new bootstrap.Modal(document.getElementById('tourModal'));
    modal.show();
    
    // Cargar primera diapositiva
    loadSlide(tourData.slides[0]);
    
    // Configurar eventos del modal
    document.getElementById('tourModal').addEventListener('hidden.bs.modal', function() {
        currentTour = null;
        currentSlideIndex = 0;
    });
}

/**
 * Cargar diapositiva
 */
function loadSlide(slide) {
    const image = document.getElementById('tourImage');
    const hotspotsContainer = document.getElementById('hotspotsContainer');
    const slideCounter = document.getElementById('slideCounter');
    
    if (!image || !hotspotsContainer || !slideCounter) return;
    
    // Cargar imagen
    image.src = slide.image;
    
    // Actualizar contador
    slideCounter.textContent = `${currentSlideIndex + 1} / ${currentTour.slides.length}`;
    
    // Actualizar botones de navegación
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');
    
    if (prevBtn) prevBtn.disabled = currentSlideIndex === 0;
    if (nextBtn) nextBtn.disabled = currentSlideIndex === currentTour.slides.length - 1;
    
    // Cargar hotspots
    loadHotspots(slide.hotspots, hotspotsContainer);
}

/**
 * Cargar hotspots
 */
function loadHotspots(hotspots, container) {
    container.innerHTML = '';
    
    hotspots.forEach(hotspot => {
        if (!hotspot.is_active) return;
        
        const hotspotElement = document.createElement('div');
        hotspotElement.className = 'hotspot';
        hotspotElement.style.left = `${hotspot.x_position}%`;
        hotspotElement.style.top = `${hotspot.y_position}%`;
        hotspotElement.innerHTML = `
            <div class="hotspot-tooltip">
                <strong>${hotspot.title}</strong><br>
                ${hotspot.description}
            </div>
        `;
        
        hotspotElement.addEventListener('click', () => {
            showHotspotDetails(hotspot);
        });
        
        container.appendChild(hotspotElement);
    });
}

/**
 * Mostrar detalles del hotspot
 */
function showHotspotDetails(hotspot) {
    const modalHtml = `
        <div class="modal fade" id="hotspotModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">${hotspot.title}</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <p>${hotspot.description}</p>
                        ${hotspot.metadata && Object.keys(hotspot.metadata).length > 0 ? 
                            `<div class="mt-3"><strong>Información adicional:</strong><pre class="mt-2">${JSON.stringify(hotspot.metadata, null, 2)}</pre></div>` : 
                            ''
                        }
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Remover modal existente si existe
    const existingModal = document.getElementById('hotspotModal');
    if (existingModal) {
        existingModal.remove();
    }
    
    // Agregar nuevo modal
    document.body.insertAdjacentHTML('beforeend', modalHtml);
    
    // Mostrar modal
    const modal = new bootstrap.Modal(document.getElementById('hotspotModal'));
    modal.show();
}

/**
 * Diapositiva anterior
 */
function previousSlide() {
    if (currentSlideIndex > 0) {
        currentSlideIndex--;
        loadSlide(currentTour.slides[currentSlideIndex]);
    }
}

/**
 * Siguiente diapositiva
 */
function nextSlide() {
    if (currentSlideIndex < currentTour.slides.length - 1) {
        currentSlideIndex++;
        loadSlide(currentTour.slides[currentSlideIndex]);
    }
}

/**
 * Cargar datos de mantenimiento
 */
function loadMaintenanceData() {
    // Cargar salas
    const roomsContainer = document.getElementById('maintenance-rooms');
    const reportsContainer = document.getElementById('maintenance-reports');
    
    if (roomsContainer) {
        roomsContainer.innerHTML = '<div class="text-center"><div class="spinner-border" role="status"><span class="visually-hidden">Cargando...</span></div></div>';
        
        axios.get(`${MAINTENANCE_API_URL}/rooms/`)
            .then(response => {
                displayMaintenanceRooms(response.data, roomsContainer);
            })
            .catch(error => {
                console.error('Error loading rooms:', error);
                roomsContainer.innerHTML = '<p class="text-danger">Error al cargar las salas</p>';
            });
    }
    
    if (reportsContainer) {
        reportsContainer.innerHTML = '<div class="text-center"><div class="spinner-border" role="status"><span class="visually-hidden">Cargando...</span></div></div>';
        
        axios.get(`${MAINTENANCE_API_URL}/reports/`)
            .then(response => {
                displayMaintenanceReports(response.data, reportsContainer);
            })
            .catch(error => {
                console.error('Error loading reports:', error);
                reportsContainer.innerHTML = '<p class="text-danger">Error al cargar los reportes</p>';
            });
    }
}

/**
 * Mostrar salas de mantenimiento
 */
function displayMaintenanceRooms(rooms, container) {
    if (rooms.length === 0) {
        container.innerHTML = '<p class="text-muted">No hay salas registradas</p>';
        return;
    }
    
    let html = '';
    
    rooms.slice(0, 5).forEach(room => {
        const statusClass = getStatusClass(room.status);
        const statusIcon = getStatusIcon(room.status);
        
        html += `
            <div class="card mb-3 border-${statusClass}">
                <div class="card-body">
                    <h6 class="card-title">
                        ${statusIcon} ${room.name}
                    </h6>
                    <p class="card-text small">
                        <strong>Dispositivos:</strong> ${room.devices_count}<br>
                        <strong>Reportes activos:</strong> ${room.active_reports_count}
                    </p>
                    <button class="btn btn-sm btn-outline-primary" onclick="viewRoomDetails(${room.id})">
                        Ver detalles
                    </button>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

/**
 * Mostrar reportes de mantenimiento
 */
function displayMaintenanceReports(reports, container) {
    if (reports.length === 0) {
        container.innerHTML = '<p class="text-muted">No hay reportes</p>';
        return;
    }
    
    let html = '';
    
    reports.slice(0, 5).forEach(report => {
        const priorityClass = getPriorityClass(report.priority);
        const priorityIcon = getPriorityIcon(report.priority);
        
        html += `
            <div class="card mb-3">
                <div class="card-body">
                    <h6 class="card-title">${report.title}</h6>
                    <p class="card-text small text-muted">${report.device_name}</p>
                    <div class="d-flex justify-content-between align-items-center">
                        <span class="badge bg-${priorityClass}">${priorityIcon} ${getPriorityText(report.priority)}</span>
                        <small class="text-muted">${formatDate(report.created_at)}</small>
                    </div>
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

/**
 * Ver detalles de sala
 */
function viewRoomDetails(roomId) {
    // Implementar vista de detalles de sala
    showNotification('Función en desarrollo', 'info');
}

/**
 * Funciones auxiliares para obtener clases e iconos
 */
function getStatusClass(status) {
    switch(status) {
        case 'green': return 'success';
        case 'yellow': return 'warning';
        case 'red': return 'danger';
        default: return 'secondary';
    }
}

function getStatusIcon(status) {
    switch(status) {
        case 'green': return '<i class="bi bi-check-circle text-success"></i>';
        case 'yellow': return '<i class="bi bi-exclamation-triangle text-warning"></i>';
        case 'red': return '<i class="bi bi-x-circle text-danger"></i>';
        default: return '<i class="bi bi-question-circle text-secondary"></i>';
    }
}

function getPriorityClass(priority) {
    switch(priority) {
        case 'critical': return 'danger';
        case 'high': return 'warning';
        case 'medium': return 'info';
        case 'low': return 'success';
        default: return 'secondary';
    }
}

function getPriorityIcon(priority) {
    switch(priority) {
        case 'critical': return '<i class="bi bi-exclamation-triangle-fill"></i>';
        case 'high': return '<i class="bi bi-exclamation-circle"></i>';
        case 'medium': return '<i class="bi bi-info-circle"></i>';
        case 'low': return '<i class="bi bi-check-circle"></i>';
        default: return '<i class="bi bi-circle"></i>';
    }
}

function getPriorityText(priority) {
    switch(priority) {
        case 'critical': return 'Crítica';
        case 'high': return 'Alta';
        case 'medium': return 'Media';
        case 'low': return 'Baja';
        default: return 'N/A';
    }
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('es-CL', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric'
    });
}

// Funciones globales para uso en templates
window.loadToursModule = loadToursModule;
window.loadMaintenanceModule = loadMaintenanceModule;
window.startTour = startTour;
window.previousSlide = previousSlide;
window.nextSlide = nextSlide;
window.showNotification = showNotification;
window.hideNotification = hideNotification;
window.installApp = installApp;
window.hideInstallPrompt = hideInstallPrompt;


