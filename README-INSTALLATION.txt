# RSOC INTELLIGENCE – paquet web iPhone

## Contenu
- `index.html` : prototype de tableau de bord.
- `manifest.webmanifest` : métadonnées d’installation.
- `service-worker.js` : cache de la version statique.
- `icons/` : icônes de l’application.

## Mise en ligne simple avec Netlify
1. Depuis un ordinateur, ouvrir https://app.netlify.com/drop
2. Décompresser ce ZIP.
3. Déposer le dossier `rsoc_intelligence_web` (ou son contenu) dans la zone de dépôt Netlify.
4. Netlify fournit une adresse HTTPS publique.
5. Ouvrir cette adresse dans Safari sur l’iPhone.
6. Dans Safari : bouton Partager > Sur l’écran d’accueil > Ajouter.

## Important
Cette version est une maquette statique. Elle ne collecte pas encore les alertes, ne se connecte pas à une base de données et n’envoie pas de notifications de veille. Le cache permet seulement de conserver l’interface statique après une première visite.
