// Main application initialization
document.addEventListener('DOMContentLoaded', () => {
    // Initialize tooltips and popovers
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Global error handler for API calls
    window.addEventListener('unhandledrejection', function(event) {
        if (event.reason.response && event.reason.response.status === 401) {
            // Unauthorized - redirect to login
            authService.logout();
        } else {
            // Show error message
            alert('An error occurred. Please try again.');
            console.error('API Error:', event.reason);
        }
    });

    // Initialize the router
    router.init();
});
