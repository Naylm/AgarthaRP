const header = document.querySelector('header');
const menu = document.querySelector('#menu');
const nav = document.querySelector('nav');
const compact = matchMedia('(max-width: 960px)');
const links = [...header.querySelectorAll('a:not(.logo)')];
const sections = [...document.querySelectorAll('main section')];

document.querySelector('#year').textContent = new Date().getFullYear();
header.classList.add('enhanced');

function setMenu(open) {
    menu.hidden = !compact.matches;
    menu.setAttribute('aria-expanded', String(open));
    nav.classList.toggle('open', open);
}

setMenu(false);
menu.addEventListener('click', () => {
    setMenu(!nav.classList.contains('open'));
    if (nav.classList.contains('open')) links[0].focus();
});
compact.addEventListener('change', () => setMenu(false));
document.addEventListener('click', event => {
    if (!menu.contains(event.target)) setMenu(false);
});
document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && nav.classList.contains('open')) {
        setMenu(false);
        menu.focus();
    }
});
header.addEventListener('focusout', event => {
    if (event.relatedTarget && !header.contains(event.relatedTarget)) setMenu(false);
});

function highlightSection() {
    const atBottom = window.scrollY + innerHeight >= document.documentElement.scrollHeight - 2;
    const current = atBottom ? sections.at(-1) : sections.findLast(section =>
        section.getBoundingClientRect().top <= header.offsetHeight + 40
    );
    for (const link of links) {
        if (link.hash === `#${current?.id}`) link.setAttribute('aria-current', 'location');
        else link.removeAttribute('aria-current');
    }
}
window.addEventListener('scroll', highlightSection, { passive: true });
window.addEventListener('resize', highlightSection);
highlightSection();

if (/^https:\/\/discord(?:\.gg\/|\.com\/invite\/)[\w-]+\/?$/.test(agartha.discord)) {
    const discord = document.querySelector('#discord');
    discord.href = agartha.discord;
    discord.hidden = false;
}

const currency = new Intl.NumberFormat('fr-FR', { style: 'currency', currency: 'EUR' });
const dialog = document.querySelector('dialog');
const form = dialog.querySelector('form');
const steam = form.querySelector('input');
const checkout = form.querySelector('button');
let selectedLink;

function openOrder(offer, price, available) {
    selectedLink = available ? offer.paymentLink : null;
    form.reset();
    steam.setCustomValidity('');
    form.hidden = !available;
    dialog.querySelector('h2').textContent = `Statut ${offer.name}`;
    dialog.querySelector('#summary').textContent = `${price} pour ${offer.days} jours, sans renouvellement automatique. ` +
        (available ? 'Après confirmation du paiement, l’équipe active le statut sur le compte indiqué.' : 'Les ventes de ce statut sont fermées pour le moment.');
    checkout.textContent = `Payer ${price} sur Stripe`;
    dialog.showModal();
}

dialog.querySelector('.close').addEventListener('click', () => dialog.close());
dialog.addEventListener('close', () => {
    selectedLink = null;
    form.reset();
});
steam.addEventListener('input', () => steam.setCustomValidity(''));
form.addEventListener('submit', event => {
    event.preventDefault();
    if (!selectedLink) return;
    if (!/^7656119[0-9]{10}$/.test(steam.value)) return;
    const id = BigInt(steam.value);
    const steamBase = 76561197960265728n;
    if (id <= steamBase || id > steamBase + 4294967295n) {
        steam.setCustomValidity('Vérifiez le SteamID64 du compte personnel.');
        steam.reportValidity();
        return;
    }
    const payment = new URL(selectedLink);
    payment.searchParams.set('client_reference_id', steam.value);
    window.location.assign(payment.href);
});

function element(tag, text) {
    const node = document.createElement(tag);
    node.textContent = text;
    return node;
}

for (const offer of agartha.offers) {
    const available = agartha.salesOpen === true && location.protocol === 'https:' &&
        /^https:\/\/buy\.stripe\.com\/[a-zA-Z0-9]+$/.test(offer.paymentLink);
    const price = currency.format(offer.cents / 100);
    const card = document.createElement('article');
    card.className = offer.id;
    const badge = new Image();
    badge.src = `Public/images/${offer.id}.webp`;
    badge.alt = '';
    badge.loading = 'lazy';
    const benefits = document.createElement('ul');
    for (const benefit of offer.benefits) benefits.append(element('li', benefit));
    const action = element('button', available ? `Acheter ${offer.name}` : `Détails ${offer.name}`);
    action.className = 'button';
    action.setAttribute('aria-haspopup', 'dialog');
    action.addEventListener('click', () => openOrder(offer, price, available));
    card.append(badge, element('h3', offer.name), element('strong', price),
        element('small', `${offer.days} jours · ${available ? 'Paiement unique' : 'Ventes fermées'}`), benefits, action);
    document.querySelector('#offers').append(card);
}
