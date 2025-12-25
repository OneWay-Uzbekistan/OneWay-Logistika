document.addEventListener('DOMContentLoaded', function () {
    // --- Add Load Modal Logic ---
    const addLoadModal = document.getElementById('add-load-modal');
    const openAddLoadModalBtn = document.getElementById('open-add-load-modal');
    const closeAddLoadModalBtn = document.getElementById('close-add-load-modal');
    const cancelAddLoadModalBtn = document.getElementById('cancel-add-load-modal');

    function openAddLoadModal() {
        if (addLoadModal) {
            addLoadModal.classList.remove('hidden');
            console.log('Add Load Modal opened!'); // Debugging log
        } else {
            console.log('Add Load Modal element not found!'); // Debugging log
        }
    }

    function closeAddLoadModal() {
        if (addLoadModal) {
            addLoadModal.classList.add('hidden');
            console.log('Add Load Modal closed!'); // Debugging log
        }
    }

    if (openAddLoadModalBtn) {
        openAddLoadModalBtn.addEventListener('click', openAddLoadModal);
        console.log('Event listener attached to openAddLoadModalBtn.'); // Debugging log
    } else {
        console.log('openAddLoadModalBtn element not found!'); // Debugging log
    }

    if (closeAddLoadModalBtn) {
        closeAddLoadModalBtn.addEventListener('click', closeAddLoadModal);
        console.log('Event listener attached to closeAddLoadModalBtn.'); // Debugging log
    }

    if (cancelAddLoadModalBtn) {
        cancelAddLoadModalBtn.addEventListener('click', closeAddLoadModal);
        console.log('Event listener attached to cancelAddLoadModalBtn.'); // Debugging log
    }

    console.log('main.js DOMContentLoaded fired for Add Load Modal debugging.'); // Debugging log

    // --- Dark/Light Mode Toggle Logic ---
    const themeToggleBtn = document.getElementById('theme-toggle');
    const themeIconSun = document.getElementById('theme-icon-sun');
    const themeIconMoon = document.getElementById('theme-icon-moon');

    const setTheme = (theme) => {
        if (theme === 'dark') {
            document.documentElement.classList.add('dark');
            themeIconSun.classList.remove('hidden');
            themeIconMoon.classList.add('hidden');
            localStorage.setItem('theme', 'dark');
        } else {
            document.documentElement.classList.remove('dark');
            themeIconSun.classList.add('hidden');
            themeIconMoon.classList.remove('hidden');
            localStorage.setItem('theme', 'light');
        }
    };

    // Apply theme on initial load
    const savedTheme = localStorage.getItem('theme');
    if (savedTheme) {
        setTheme(savedTheme);
    } else if (window.matchMedia('(prefers-color-scheme: dark)').matches) {
        setTheme('dark');
    } else {
        setTheme('light');
    }

    // Toggle theme on button click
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