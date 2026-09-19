/* ===== MOBILE NAV ===== */
const menuBtn = document.getElementById("menu-btn");
const navLinks = document.getElementById("nav-links");
const menuBtnIcon = menuBtn.querySelector("i");

menuBtn.addEventListener("click", () => {
    navLinks.classList.toggle("open");
    const isOpen = navLinks.classList.contains("open");
    menuBtnIcon.setAttribute("class", isOpen ? "ri-close-line" : "ri-menu-line");
});

navLinks.addEventListener("click", () => {
    navLinks.classList.remove("open");
    menuBtnIcon.setAttribute("class", "ri-menu-line");
});

/* ===== HERO SCROLL REVEAL (existing library, kept) ===== */
const prefersReducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

if (!prefersReducedMotion && window.ScrollReveal) {
    const scrollRevealOption = { distance: "50px", origin: "bottom", duration: 1000 };

    ScrollReveal().reveal(".header__image img", { ...scrollRevealOption, distance: "30px" });
    ScrollReveal().reveal(".header__content .eyebrow", { delay: 200 });
    ScrollReveal().reveal(".header__content h1", { delay: 500 });
    ScrollReveal().reveal(".header__content p", { ...scrollRevealOption, delay: 900 });
    ScrollReveal().reveal(".header__content form", { ...scrollRevealOption, delay: 1300 });
    ScrollReveal().reveal(".header__image__card", { duration: 1000, interval: 500, delay: 1800 });
}

/* ===== STAGGERED REVEAL FOR EVERY OTHER SECTION ===== */
const revealTargets = document.querySelectorAll(
    ".stat, .destination__card, .package__card, .about__image, .about__content > *, " +
    ".step, .testimonial__card, .blog__card, .newsletter__inner > *, .contact__info, .contact__form, .section__head > *"
);

revealTargets.forEach((el, i) => {
    el.setAttribute("data-reveal", "");
    el.style.transitionDelay = prefersReducedMotion ? "0s" : `${(i % 4) * 0.12}s`;
});

if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("revealed");
                    observer.unobserve(entry.target);
                }
            });
        },
        { threshold: 0.15 }
    );
    revealTargets.forEach((el) => observer.observe(el));
} else {
    revealTargets.forEach((el) => el.classList.add("revealed"));
}

/* ===== FORM HANDLERS (front-end only — wire up to a backend when ready) ===== */
function handleFormSubmit(formId, successMessage) {
    const form = document.getElementById(formId);
    if (!form) return;
    form.addEventListener("submit", (e) => {
        e.preventDefault();
        const button = form.querySelector("button");
        const original = button.textContent;
        button.textContent = "Sending...";
        button.disabled = true;
        setTimeout(() => {
            button.textContent = successMessage;
            form.reset();
            setTimeout(() => {
                button.textContent = original;
                button.disabled = false;
            }, 2000);
        }, 800);
    });
}

handleFormSubmit("search-form", "Searching...");
handleFormSubmit("newsletter-form", "Subscribed!");
handleFormSubmit("contact-form", "Message Sent!");
