# Mémoire des Déportés — SEO Manager

Tableau de bord personnel pour suivre les indicateurs SEO, les backlinks et les démarches de prospection des mairies.

## Mise en ligne avec GitHub Pages

1. Créez un dépôt GitHub nommé `memoire-des-deportes-seo`.
2. Envoyez le contenu de ce dossier à la racine du dépôt.
3. Dans **Settings → Pages**, choisissez **GitHub Actions** comme source de publication.
4. Le workflow `Deploy GitHub Pages` publiera automatiquement le site à chaque mise à jour de la branche `main`.
5. L'adresse sera de la forme `https://VOTRE-PSEUDO.github.io/memoire-des-deportes-seo/`.

## Structure

```text
memoire-des-deportes-seo/
├── index.html                 # Application web
├── README.md                  # Présentation et installation
├── LICENSE                    # Licence MIT
├── .nojekyll                  # Désactive le traitement Jekyll
├── .gitignore                 # Exclut les sauvegardes locales
├── assets/
│   └── images/                # Images et icônes du projet
├── docs/                      # Documentation complémentaire
├── backups/                   # Sauvegardes locales (non publiées)
├── exports/                   # Exports CSV locaux (non publiés)
└── .github/
    └── workflows/
        └── pages.yml          # Publication GitHub Pages
```

## Données et confidentialité

L'application actuelle enregistre ses données dans le stockage local du navigateur (localStorage). Les données ne sont pas synchronisées entre appareils. Exportez régulièrement une sauvegarde JSON depuis l'onglet **Sauvegardes**.

Ne placez pas de sauvegardes JSON, de listes de contacts, d'adresses e-mail privées ou d'autres données personnelles dans le dépôt GitHub. Les dossiers `backups/` et `exports/` sont ignorés par Git.

## Import Ahrefs

L'application permet de saisir des relevés Ahrefs et d'importer des CSV. La détection des nouveaux liens compare deux exports CSV et dépend de la présence d'une colonne contenant les URL des pages référentes.

## État du projet

Première version fonctionnelle : tableau de bord, gestion des backlinks, prospection, historique Ahrefs, comparaison CSV, export et sauvegarde JSON.
