const mobileMenuButton = document.getElementById('mobile-menu-button');
const mobileMenu = document.getElementById('mobile-menu');
const navLinks = document.querySelectorAll('.mobile-link');

if (mobileMenuButton) {
    mobileMenuButton.addEventListener('click', () => {
        if(mobileMenu) mobileMenu.classList.toggle('hidden');
    });
}

if (navLinks) {
    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            if(mobileMenu) mobileMenu.classList.add('hidden');
        });
    });
}

const themeToggleBtn = document.getElementById('theme-toggle');
const themeToggleDarkIcon = document.getElementById('theme-toggle-dark-icon');
const themeToggleLightIcon = document.getElementById('theme-toggle-light-icon');

const setTheme = (theme) => {
    if (theme === 'dark') {
        document.documentElement.classList.add('dark');
        if(themeToggleLightIcon) themeToggleLightIcon.classList.add('hidden');
        if(themeToggleDarkIcon) themeToggleDarkIcon.classList.remove('hidden');
        localStorage.setItem('color-theme', 'dark');
    } else {
        document.documentElement.classList.remove('dark');
        if(themeToggleDarkIcon) themeToggleDarkIcon.classList.add('hidden');
        if(themeToggleLightIcon) themeToggleLightIcon.classList.remove('hidden');
        localStorage.setItem('color-theme', 'light');
    }
};

const savedTheme = localStorage.getItem('color-theme');
if (savedTheme) {
    setTheme(savedTheme);
} else {
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {
        setTheme('dark');
    } else {
        setTheme('light');
    }
}

if (themeToggleBtn) {
    themeToggleBtn.addEventListener('click', () => {
        const currentTheme = localStorage.getItem('color-theme') || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
        setTheme(currentTheme === 'dark' ? 'light' : 'dark');
    });
}

// Modal script for placeholder buttons (if they exist)
const openModalBtn = document.getElementById('open-app-modal');
const openModalBtn2 = document.getElementById('open-app-modal-2');

if(openModalBtn || openModalBtn2) {
    const closeModalBtn = document.getElementById('close-app-modal');
    const modalOverlay = document.getElementById('app-modal-overlay');

    const openModal = () => modalOverlay.classList.remove('hidden');
    const closeModal = () => modalOverlay.classList.add('hidden');

    if(openModalBtn) openModalBtn.addEventListener('click', openModal);
    if(openModalBtn2) openModalBtn2.addEventListener('click', openModal);
    if(closeModalBtn) closeModalBtn.addEventListener('click', closeModal);
    if(modalOverlay) modalOverlay.addEventListener('click', (event) => {
        if (event.target === modalOverlay) closeModal();
    });
}
