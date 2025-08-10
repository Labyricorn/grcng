// Simple router implementation
const router = {
    routes: {
        '/login': {
            template: '/templates/login.html',
            requiresAuth: false
        },
        '/systems': {
            template: '/templates/systems.html',
            requiresAuth: true
        },
        '/poam': {
            template: '/templates/poam.html',
            requiresAuth: true
        },
        '/documents': {
            template: '/templates/documents.html',
            requiresAuth: true
        },
        '/monitoring': {
            template: '/templates/monitoring.html',
            requiresAuth: true
        }
    },

    init: () => {
        // Handle navigation
        window.addEventListener('hashchange', router.handleRoute);
        window.addEventListener('load', router.handleRoute);
    },

    handleRoute: async () => {
        let hash = window.location.hash || '#/login';
        hash = hash.slice(1); // Remove the # symbol

        // Check if route exists
        const route = router.routes[hash];
        if (!route) {
            window.location.hash = '/login';
            return;
        }

        // Check authentication
        if (route.requiresAuth && !authService.isAuthenticated()) {
            window.location.hash = '/login';
            return;
        }

        try {
            const mainContent = document.querySelector('#mainContent');
            const response = await fetch(route.template);
            const html = await response.text();
            mainContent.innerHTML = html;

            // Initialize page-specific JavaScript
            if (route.init) {
                route.init();
            }
        } catch (error) {
            console.error('Error loading template:', error);
        }
    }
};

// Initialize router when DOM is loaded
document.addEventListener('DOMContentLoaded', router.init);
