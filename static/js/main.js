'use strict';

// ── Nav: transparent → solid on scroll ──────────────────────────
const nav = document.getElementById('nav');
function updateNav() {
    nav.classList.toggle('nav--scrolled', window.scrollY > 20);
}
window.addEventListener('scroll', updateNav, { passive: true });
updateNav();

// ── Mobile hamburger ─────────────────────────────────────────────
const hamburger  = document.getElementById('hamburger');
const navLinks   = document.getElementById('navLinks');

hamburger.addEventListener('click', () => {
    const open = hamburger.classList.toggle('open');
    navLinks.classList.toggle('open', open);
    hamburger.setAttribute('aria-expanded', open);
    document.body.style.overflow = open ? 'hidden' : '';
});

// Close nav when a link is clicked
navLinks.querySelectorAll('.nav__link').forEach(link => {
    link.addEventListener('click', () => {
        hamburger.classList.remove('open');
        navLinks.classList.remove('open');
        hamburger.setAttribute('aria-expanded', 'false');
        document.body.style.overflow = '';
    });
});

// ── Sections + side-dot nav + slide counter ──────────────────────
const sideNav    = document.getElementById('sideNav');
const sideDots   = sideNav ? Array.from(sideNav.querySelectorAll('.side-nav__dot')) : [];
const counterEl  = document.getElementById('slideCounter');
const counterNum = counterEl ? counterEl.querySelector('.slide-counter__current') : null;
const sections   = Array.from(document.querySelectorAll('[data-section]'));

function pad(n) { return String(n + 1).padStart(2, '0'); }

function getActiveSection() {
    const mid = window.scrollY + window.innerHeight / 2;
    let active = 0;
    for (let i = 0; i < sections.length; i++) {
        const rect = sections[i].getBoundingClientRect();
        const top  = rect.top + window.scrollY;
        if (mid >= top) active = i;
    }
    return active;
}

function updateSectionUI() {
    const idx = getActiveSection();

    // Update side dots
    sideDots.forEach((dot, i) => {
        dot.classList.toggle('active', i === idx);
    });

    // Update slide counter
    if (counterNum) {
        const next = pad(idx);
        if (counterNum.textContent !== next) {
            counterNum.style.animation = 'none';
            counterNum.offsetHeight;    // reflow
            counterNum.style.animation = '';
            counterNum.textContent = next;
        }
    }
}

window.addEventListener('scroll', updateSectionUI, { passive: true });
updateSectionUI();

// Side dot click → scroll to section
sideDots.forEach((dot, i) => {
    dot.addEventListener('click', () => {
        if (sections[i]) {
            sections[i].scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
    });
});

// ── Scroll reveal (IntersectionObserver) ────────────────────────
const revealEls = document.querySelectorAll('.reveal-up, .reveal-left, .reveal-right');

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('revealed');
            observer.unobserve(entry.target);
        }
    });
}, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });

revealEls.forEach(el => observer.observe(el));
