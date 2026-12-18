---
name: flyer-gmc
description: Crée les flyers et visuels de GMC ASSURANCES S.A. / agent SOJEBO ASSUR SARL (Bureau de Souscription de Kondengui) à partir d'une simple idée, d'un contexte ou d'un message. L'en-tête et le pied de page officiels sont conservés au pixel près ; le titre, les textes, la photo et la mise en page du centre sont créés pour chaque message. Utilise cette skill dès que l'utilisateur parle d'un flyer, d'une affiche, d'un visuel, d'une publication WhatsApp/Facebook/TikTok, de vœux (bonne semaine, bon mois, fêtes), d'une annonce, d'une promo ou d'une campagne pour GMC, SOJEBO ou le bureau de Kondengui, même s'il ne dit pas « flyer » (ex. « fais-moi le visuel pour la fête du travail »).
---

# Flyer GMC Assurances

L'utilisateur donne une idée (« bonne semaine », « offre moto », « fermeture le 25 décembre »…).
Tu produis un flyer PNG 1121×1403 px (portrait 4:5) prêt à publier.

## Ce qui est verrouillé et ce qui est libre

**Verrouillé :** l'en-tête (logo GMC + bandeau marine « GMC ASSURANCE S.A. / Agent SOJEBO ASSUR SARL /
Bureau de Souscription de Kondengui ») et le pied de page (WhatsApp 695 40 82 24, Facebook « GMC Assurance S.A Agent général sojebo ASSUR SARL. Bureau de Kondengui », TikTok @manicperl).
Ce sont des images extraites du flyer de référence `assets/reference-flyer-gmc.png` (le seul modèle officiel ; `assets/header-banner.png`, `assets/header-logo.png`,
`assets/footer.png`). `scripts/render.js` les superpose toujours par-dessus le reste.
Ne les modifie pas, ne les redessine pas en HTML et ne les génère pas avec une IA d'images.
C'est la garantie que l'identité de marque reste intacte d'un flyer à l'autre.

**Libre :** toute la zone centrale (titre, messages, photo, badges, pastilles, fond, mise en page).
Elle change à chaque flyer selon le message, mais respecte la charte ci-dessous pour que la série reste
reconnaissable.

## Déroulé

### 1. Comprendre la demande
Repère l'objectif : vœux, annonce pratique, offre commerciale, sensibilisation (prudence routière…).
Repère aussi la date ou l'occasion, le public visé et les informations factuelles (dates, horaires, conditions).
S'il manque une information factuelle indispensable, pose une seule question courte.
Ne jamais inventer de prix, de taux, de garanties ou de conditions d'assurance : un flyer d'assureur
engage l'entreprise.

### 2. Proposer les textes et la mise en page, puis attendre la validation
Présente à l'utilisateur, en une fois :
- le **titre** sur 2 lignes (ligne 1 en marine, ligne 2 en rouge, se termine souvent par « ! ») ;
- le **message principal** (encadré rouge, 30 mots maximum) et les éléments secondaires
  (phrase de signature, badge, pastilles, slogan ou appel à l'action) ;
- le **modèle de mise en page** choisi (voir plus bas) et une phrase décrivant la photo prévue.

Attends son accord ou ses corrections avant de générer la photo.
**Pourquoi :** une photo IA coûte des crédits et du temps, alors qu'un texte se corrige en une seconde.

Règles d'écriture :
- Français impeccable, accents compris (« Quelle que soit », pas « Quelque soit »). Ton chaleureux et professionnel.
- Noms exacts : « GMC ASSURANCES S.A. », « SOJEBO ASSUR SARL », « Bureau de Souscription de Kondengui ».
- Court : le flyer se lit sur un téléphone, en 3 secondes. Une idée par bloc.
- Les mots mis en valeur dans l'encadré rouge passent en jaune italique avec `<em>`
  (par exemple les noms de fêtes ou des valeurs comme *sécurité* ou *sérénité*).
- Le téléphone, la page Facebook et le TikTok sont déjà dans le pied de page : inutile de les répéter.

### 3. Obtenir la photo
- Si l'utilisateur fournit une photo, utilise-la.
- Sinon, génère-la avec l'outil de génération d'images disponible dans la session
  (connecteur d'images ou outil fourni par l'utilisateur). Une seule génération à la fois, sans relancer
  automatiquement en cas d'échec : chaque génération est facturée.
- Si aucun outil d'image n'est disponible, propose le **modèle C** (sans photo) ou demande une photo.

Guide pour le prompt de la photo (à adapter au message) :
- Photo réaliste, lumière naturelle, nette, style publicitaire professionnel.
- Contexte camerounais (Yaoundé : rues, quartiers, végétation tropicale, véhicules courants) et personnes
  d'Afrique centrale. Tenue professionnelle bleu marine pour un conseiller GMC si un personnage est présent.
- Couleurs dominantes en accord avec la charte : bleu marine, rouge, blanc.
- **Aucun texte, logo, plaque lisible ni filigrane dans l'image** : tous les textes sont ajoutés par le gabarit.
- Cadrage selon le modèle : A → portrait vertical, sujet sur le **tiers droit**, moitié gauche dégagée
  (ciel, flou) ; B → format paysage, sujet centré, espace en haut.
- Pour une occasion (Noël, fête du Travail, rentrée, saison des pluies…), mets le contexte **dans la photo**
  (décor, accessoires) plutôt que des clip-arts.

### 4. Écrire la zone centrale
Copie le modèle le plus proche depuis `assets/modeles/` vers un fichier de travail (par exemple `milieu.html`),
puis adapte-le : textes, tailles, positions, icônes, couleurs de fond.
Tu peux aussi créer une mise en page nouvelle si le message le justifie, avec les composants de
`assets/gmc.css`.

| Modèle | Usage idéal |
|---|---|
| `A-photo-heros.html` | Vœux, messages de marque : photo plein cadre, textes à gauche sur voile blanc |
| `B-annonce-pastilles.html` | Offre, produit, campagne : titre, photo encadrée, 3 à 5 pastilles d'avantages |
| `C-graphique.html` | Info pratique (horaires, fermeture, rappel) ou quand il n'y a pas de photo |

Contraintes techniques :
- Le fragment est inséré dans un conteneur absolu de 1121×1403 px. Positionne les blocs en `position:absolute`.
- **Zone sûre pour le texte : de y = 190 px à y = 1200 px.** Au-dessus, c'est l'en-tête ; en dessous, le pied
  de page. Le fond et la photo peuvent, eux, couvrir toute la page : ils passent sous le cadre.
- La photo s'insère avec `{{PHOTO}}` (remplacé par le script). Les icônes blanches disponibles sont dans
  `assets/icones/` (`voiture`, `taxi`, `camion`, `moto`, `bus`, `bouclier`, `maison`, `sante`, `parapluie`,
  `calendrier`, `telephone`, `cadeau`, `etoile`, `poignee-main`, `document`, `route`). Utilise-les via
  `<img src="icones/NOM.svg">`.

### 5. Générer et contrôler
```bash
node <chemin-skill>/scripts/render.js --milieu milieu.html --photo photo.jpg --sortie flyer-gmc-AAAA-MM-JJ-sujet.png
```
(`--photo` est inutile si le fragment n'utilise pas `{{PHOTO}}` ; `--jpg` produit un JPEG plus léger.)

- Code 0 : contrôles automatiques OK.
- Code 2 : le script liste les problèmes (texte caché sous l'en-tête ou le pied, texte coupé, image manquante).
  Corrige le fragment et relance.
- Ensuite, **regarde toujours l'image produite**. Le script ne voit pas tout : vérifie la lisibilité du texte
  sur la photo, l'absence de chevauchement entre les blocs, un visage non masqué par un encadré et l'équilibre
  général. Si besoin, ajuste et relance.

Prérequis : Node.js et Playwright (`npm i playwright && npx playwright install chromium`).

### 6. Livrer
Envoie le PNG à l'utilisateur avec une ligne de résumé (titre et modèle utilisé). Propose une variante si une
alternative évidente existe, par exemple une autre photo ou l'autre modèle.

## Charte graphique (zone centrale)

Le flyer de référence (`assets/reference-flyer-gmc.png`) est la seule source d'inspiration : regarde-le pour le
ton, la densité d'information et le style des blocs. Ne reprends pas sa zone centrale à l'identique ; elle doit
changer selon le message.

- **Couleurs :** marine `#0F2A5C`, rouge `#E30613`, blanc. Bleu clair `#2EA3F2` et jaune `#FFE14A` seulement
  en accent. Évite toute autre couleur dominante : c'est ce qui rend la série reconnaissable.
- **Police :** Poppins, déjà chargée par `gmc.css`. Titres en Black Italic, textes en Bold ou SemiBold,
  jamais en dessous de 19 px.
- **Titre signature :** classe `.titre` avec `.l1` (marine) et `.l2` (rouge), suivie de `.souligne`.
  Sur fond sombre, ajoute `sur-sombre`.
- **Composants** de `gmc.css` : `.encadre-rouge`, `.encadre-marine`, `.barre` (paragraphe avec barre rouge),
  `.badge` (bouclier + texte), `.pastilles`/`.pastille`, `.slogan`, `.cta`, `.ruban`, `.coches`,
  et les voiles `.voile-gauche`, `.voile-haut`, `.voile-bas` pour garder le texte lisible sur une photo.
- Les coins sont arrondis, les ombres franches, et les bordures blanches entourent les blocs colorés,
  comme sur les flyers d'origine.
