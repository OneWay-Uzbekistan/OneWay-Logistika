// main/static/main/main.js

// --- Global WebSocket Logic ---
let sharedSocket = null;

function connectSharedSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws/shippers/`;

    console.log("Connecting shared WebSocket...");
    sharedSocket = new WebSocket(wsUrl);

    sharedSocket.onopen = function(e) {
        console.log("Shared WebSocket connection established.");
    };

    sharedSocket.onmessage = function(event) {
        const data = JSON.parse(event.data);
        console.log("Shared WebSocket message received:", data);

        // Dispatch custom events that other scripts can listen to
        document.dispatchEvent(new CustomEvent('websocket-message', { detail: data }));
    };

    sharedSocket.onclose = function(event) {
        console.error('Shared WebSocket closed unexpectedly. Reconnecting in 5 seconds...');
        sharedSocket = null;
        setTimeout(connectSharedSocket, 5000);
    };

    sharedSocket.onerror = function(err) {
        console.error('Shared WebSocket error:', err);
        sharedSocket.close(); // This will trigger the onclose event and reconnection logic
    };
}

// --- Sidebar, Theme, and other UI Logic ---
document.addEventListener('DOMContentLoaded', function () {
    // Connect the shared socket once the DOM is loaded
    connectSharedSocket();

    // The rest of your UI logic for sidebar, theme, etc.
    const sidebar = document.getElementById('sidebar');
    const openSidebarBtn = document.getElementById('open-sidebar');
    const closeSidebarBtn = document.getElementById('close-sidebar');
    let overlay = null;

    const openSidebar = () => {
        if (sidebar) {
            sidebar.classList.remove('-translate-x-full');
            if (!overlay) {
                overlay = document.createElement('div');
                overlay.className = 'fixed inset-0 bg-black bg-opacity-50 z-10 md:hidden';
                overlay.id = 'sidebar-overlay';
                document.body.appendChild(overlay);
                overlay.addEventListener('click', closeSidebar);
            }
            overlay.classList.remove('hidden');
        }
    };

    const closeSidebar = () => {
        if (sidebar) {
            sidebar.classList.add('-translate-x-full');
            if (overlay) {
                overlay.classList.add('hidden');
            }
        }
    };

    if (openSidebarBtn) {
        openSidebarBtn.addEventListener('click', openSidebar);
    }
    if (closeSidebarBtn) {
        closeSidebarBtn.addEventListener('click', closeSidebar);
    }

    const themeToggleBtn = document.getElementById('theme-toggle');
    const themeIconSun = document.getElementById('theme-icon-sun');
    const themeIconMoon = document.getElementById('theme-icon-moon');

    const setTheme = (theme) => {
        if (theme === 'dark') {
            document.documentElement.classList.add('dark');
            if(themeIconSun) themeIconSun.classList.remove('hidden');
            if(themeIconMoon) themeIconMoon.classList.add('hidden');
            localStorage.setItem('theme', 'dark');
        } else {
            document.documentElement.classList.remove('dark');
            if(themeIconSun) themeIconSun.classList.add('hidden');
            if(themeIconMoon) themeIconMoon.classList.remove('hidden');
            localStorage.setItem('theme', 'light');
        }
    };

    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
        setTheme(savedTheme);
    } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
        setTheme('dark');
    } else {
        setTheme('light');
    }

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener('click', () => {
            if (document.documentElement.classList.contains('dark')) {
                setTheme('light');
            } else {
                setTheme('dark');
            }
        });
    }
});
