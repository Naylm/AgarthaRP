// Liens publics uniquement. Laisser vide pour suspendre les ventes.
// Avant activation, aligner prix, durée et avantages avec les offres Stripe et le serveur.
// Utiliser un Payment Link distinct par statut, en paiement unique.
const agartha = {
    discord: 'https://discord.gg/fWsfGmDaDz',
    // Avant ouverture, actualiser les mentions, les conditions de vente et la notice de confidentialité.
    salesOpen: false,
    offers: [
        {
            id: 'vip',
            name: 'VIP',
            cents: 499,
            days: 30,
            benefits: ['Badge VIP en jeu', 'Rôle VIP sur Discord'],
            paymentLink: ''
        },
        {
            id: 'premium',
            name: 'Premium',
            cents: 999,
            days: 30,
            benefits: ['Badge Premium en jeu', 'Rôle Premium sur Discord', 'Couleur de pseudo personnalisée'],
            paymentLink: ''
        }
    ]
};
