/**
 * CampusCare Service Worker
 * PWA functionality for offline support and caching
 */

const CACHE_NAME = 'campuscare-v1';
const STATIC_CACHE_NAME = 'campuscare-static-v1';
const DYNAMIC_CACHE_NAME = 'campuscare-dynamic-v1';

// Archivos estáticos para cachear
const STATIC_FILES = [
    '/',
    '/static/css/main.css',
    '/static/js/main.js',
    '/static/js/sw.js',
    '/static/manifest.json',
    '/static/icons/icon-192x192.png',
    '/static/icons/icon-512x512.png',
    'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css',
    'https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js',
    'https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.0/font/bootstrap-icons.css',
    'https://cdn.jsdelivr.net/npm/axios/dist/axios.min.js'
];

// Evento de instalación
self.addEventListener('install', event => {
    console.log('Service Worker: Instalando...');
    
    event.waitUntil(
        caches.open(STATIC_CACHE_NAME)
            .then(cache => {
                console.log('Service Worker: Cacheando archivos estáticos');
                return cache.addAll(STATIC_FILES);
            })
            .then(() => {
                console.log('Service Worker: Instalación completada');
                return self.skipWaiting();
            })
            .catch(error => {
                console.error('Service Worker: Error en instalación:', error);
            })
    );
});

// Evento de activación
self.addEventListener('activate', event => {
    console.log('Service Worker: Activando...');
    
    event.waitUntil(
        caches.keys()
            .then(cacheNames => {
                return Promise.all(
                    cacheNames.map(cacheName => {
                        if (cacheName !== STATIC_CACHE_NAME && cacheName !== DYNAMIC_CACHE_NAME) {
                            console.log('Service Worker: Eliminando cache obsoleto:', cacheName);
                            return caches.delete(cacheName);
                        }
                    })
                );
            })
            .then(() => {
                console.log('Service Worker: Activación completada');
                return self.clients.claim();
            })
    );
});

// Evento de fetch
self.addEventListener('fetch', event => {
    const request = event.request;
    const url = new URL(request.url);
    
    // Estrategia de cache para diferentes tipos de recursos
    if (request.method === 'GET') {
        // Archivos estáticos - Cache First
        if (isStaticFile(request)) {
            event.respondWith(cacheFirst(request));
        }
        // API requests - Network First con fallback a cache
        else if (isApiRequest(request)) {
            event.respondWith(networkFirst(request));
        }
        // Páginas HTML - Network First con fallback a cache
        else if (isHtmlRequest(request)) {
            event.respondWith(networkFirst(request));
        }
        // Otros recursos - Stale While Revalidate
        else {
            event.respondWith(staleWhileRevalidate(request));
        }
    }
});

/**
 * Estrategia Cache First
 * Para archivos estáticos que no cambian frecuentemente
 */
async function cacheFirst(request) {
    try {
        const cachedResponse = await caches.match(request);
        if (cachedResponse) {
            return cachedResponse;
        }
        
        const networkResponse = await fetch(request);
        if (networkResponse.ok) {
            const cache = await caches.open(STATIC_CACHE_NAME);
            cache.put(request, networkResponse.clone());
        }
        return networkResponse;
    } catch (error) {
        console.error('Cache First error:', error);
        return new Response('Recurso no disponible offline', {
            status: 503,
            statusText: 'Service Unavailable'
        });
    }
}

/**
 * Estrategia Network First
 * Para API requests y páginas HTML
 */
async function networkFirst(request) {
    try {
        const networkResponse = await fetch(request);
        if (networkResponse.ok) {
            const cache = await caches.open(DYNAMIC_CACHE_NAME);
            cache.put(request, networkResponse.clone());
        }
        return networkResponse;
    } catch (error) {
        console.log('Network First: Red no disponible, usando cache');
        const cachedResponse = await caches.match(request);
        if (cachedResponse) {
            return cachedResponse;
        }
        
        // Fallback para páginas HTML
        if (isHtmlRequest(request)) {
            return caches.match('/');
        }
        
        return new Response('Recurso no disponible offline', {
            status: 503,
            statusText: 'Service Unavailable'
        });
    }
}

/**
 * Estrategia Stale While Revalidate
 * Para recursos que pueden actualizarse en segundo plano
 */
async function staleWhileRevalidate(request) {
    const cache = await caches.open(DYNAMIC_CACHE_NAME);
    const cachedResponse = await cache.match(request);
    
    const fetchPromise = fetch(request).then(networkResponse => {
        if (networkResponse.ok) {
            cache.put(request, networkResponse.clone());
        }
        return networkResponse;
    }).catch(error => {
        console.log('Stale While Revalidate: Error de red:', error);
        return cachedResponse;
    });
    
    return cachedResponse || fetchPromise;
}

/**
 * Verificar si es un archivo estático
 */
function isStaticFile(request) {
    const url = new URL(request.url);
    return url.pathname.startsWith('/static/') ||
           url.hostname === 'cdn.jsdelivr.net' ||
           url.pathname.endsWith('.css') ||
           url.pathname.endsWith('.js') ||
           url.pathname.endsWith('.png') ||
           url.pathname.endsWith('.jpg') ||
           url.pathname.endsWith('.jpeg') ||
           url.pathname.endsWith('.gif') ||
           url.pathname.endsWith('.svg') ||
           url.pathname.endsWith('.ico');
}

/**
 * Verificar si es una petición a la API
 */
function isApiRequest(request) {
    const url = new URL(request.url);
    return url.pathname.startsWith('/api/');
}

/**
 * Verificar si es una petición HTML
 */
function isHtmlRequest(request) {
    return request.headers.get('accept')?.includes('text/html');
}

// Manejo de notificaciones push
self.addEventListener('push', event => {
    console.log('Service Worker: Notificación push recibida');
    
    let notificationData = {
        title: 'CampusCare',
        body: 'Tienes una nueva notificación',
        icon: '/static/icons/icon-192x192.png',
        badge: '/static/icons/icon-192x192.png',
        tag: 'campuscare-notification',
        requireInteraction: false,
        actions: [
            {
                action: 'open',
                title: 'Abrir',
                icon: '/static/icons/icon-192x192.png'
            },
            {
                action: 'close',
                title: 'Cerrar'
            }
        ]
    };
    
    if (event.data) {
        try {
            const data = event.data.json();
            notificationData = { ...notificationData, ...data };
        } catch (error) {
            console.error('Error parsing push data:', error);
        }
    }
    
    event.waitUntil(
        self.registration.showNotification(notificationData.title, notificationData)
    );
});

// Manejo de clics en notificaciones
self.addEventListener('notificationclick', event => {
    console.log('Service Worker: Notificación clickeada');
    
    event.notification.close();
    
    if (event.action === 'close') {
        return;
    }
    
    // Abrir o enfocar la aplicación
    event.waitUntil(
        clients.matchAll({ type: 'window', includeUncontrolled: true })
            .then(clientList => {
                // Si ya hay una ventana abierta, enfocarla
                for (const client of clientList) {
                    if (client.url.includes(self.location.origin) && 'focus' in client) {
                        return client.focus();
                    }
                }
                
                // Si no hay ventanas abiertas, abrir una nueva
                if (clients.openWindow) {
                    return clients.openWindow('/');
                }
            })
    );
});

// Sincronización en segundo plano
self.addEventListener('sync', event => {
    console.log('Service Worker: Sincronización en segundo plano');
    
    if (event.tag === 'background-sync') {
        event.waitUntil(doBackgroundSync());
    }
});

/**
 * Realizar sincronización en segundo plano
 */
async function doBackgroundSync() {
    try {
        // Aquí se pueden implementar tareas de sincronización
        // como enviar datos pendientes, actualizar cache, etc.
        console.log('Realizando sincronización en segundo plano...');
        
        // Ejemplo: actualizar datos del dashboard
        const response = await fetch('/api/maintenance/dashboard/');
        if (response.ok) {
            const data = await response.json();
            // Actualizar cache con nuevos datos
            const cache = await caches.open(DYNAMIC_CACHE_NAME);
            await cache.put('/api/maintenance/dashboard/', response.clone());
        }
    } catch (error) {
        console.error('Error en sincronización en segundo plano:', error);
    }
}

// Manejo de mensajes del cliente
self.addEventListener('message', event => {
    console.log('Service Worker: Mensaje recibido:', event.data);
    
    if (event.data && event.data.type === 'SKIP_WAITING') {
        self.skipWaiting();
    }
    
    if (event.data && event.data.type === 'GET_VERSION') {
        event.ports[0].postMessage({ version: CACHE_NAME });
    }
});

// Limpieza periódica del cache
self.addEventListener('periodicsync', event => {
    if (event.tag === 'cache-cleanup') {
        event.waitUntil(cleanupCache());
    }
});

/**
 * Limpiar cache obsoleto
 */
async function cleanupCache() {
    try {
        const cacheNames = await caches.keys();
        const dynamicCache = await caches.open(DYNAMIC_CACHE_NAME);
        const requests = await dynamicCache.keys();
        
        // Eliminar entradas más antiguas si el cache es muy grande
        if (requests.length > 100) {
            const requestsToDelete = requests.slice(0, 20);
            await Promise.all(
                requestsToDelete.map(request => dynamicCache.delete(request))
            );
        }
    } catch (error) {
        console.error('Error en limpieza de cache:', error);
    }
}

console.log('Service Worker: Cargado y listo');


