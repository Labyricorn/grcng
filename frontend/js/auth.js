// Auth service for managing user authentication
const authService = {
    isAuthenticated: () => {
        return !!localStorage.getItem('access_token');
    },

    login: async (username, password) => {
        try {
            const response = await apiService.login(username, password);
            localStorage.setItem('access_token', response.access_token);
            window.location.hash = '/systems';
            return true;
        } catch (error) {
            console.error('Login failed:', error);
            return false;
        }
    },

    logout: () => {
        localStorage.removeItem('access_token');
        window.location.hash = '/login';
    },

    getToken: () => {
        return localStorage.getItem('access_token');
    }
};

// Login form handler
document.addEventListener('DOMContentLoaded', () => {
    const loginForm = document.querySelector('#loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            const username = document.querySelector('#username').value;
            const password = document.querySelector('#password').value;
            const success = await authService.login(username, password);
            if (!success) {
                alert('Login failed. Please check your credentials.');
            }
        });
    }

    // Logout button handler
    const logoutBtn = document.querySelector('#logout');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', (e) => {
            e.preventDefault();
            authService.logout();
        });
    }
});
