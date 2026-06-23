document.addEventListener('DOMContentLoaded', () => {
    const btn = document.getElementById('mobileMenuBtn');
    const menu = document.getElementById('navMenu');
    const header = document.querySelector('.header-container');


    btn.addEventListener('click', (e) => {
        e.stopPropagation();
        const isActive = menu.classList.toggle('active');
        btn.textContent = isActive ? '✕' : '☰';
        document.body.style.overflow = isActive ? 'hidden' : '';
    });

    document.addEventListener('click', (e) => {
        if (menu.classList.contains('active') && !header.contains(e.target) && !btn.contains(e.target)) {
            closeMenu();
        }
    });

    menu.querySelectorAll('a, button').forEach(el => {
        el.addEventListener('click', closeMenu);
    });

    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && menu.classList.contains('active')) closeMenu();
    });

    function closeMenu() {
        menu.classList.remove('active');
        btn.textContent = '☰';
        document.body.style.overflow = '';
    }
});