---
name: flyer-gmc
description: Crée les flyers et visuels de GMC ASSURANCES S.A. / agent SOJEBO ASSUR SARL (Bureau de Souscription Kondengui) à partir d'une simple idée, d'un contexte ou d'un message. L'en-tête et le pied de page officiels (logo, agent, bureau, WhatsApp, Facebook, TikTok) sont verrouillés ; le titre, les textes, la photo et la mise en page du centre sont créés pour chaque message, dans un style professionnel épuré. Utilise cette skill dès que l'utilisateur parle d'un flyer, d'une affiche, d'un visuel, d'une publication WhatsApp/Facebook/TikTok, de vœux (bonne semaine, bon mois, fêtes), d'une annonce, d'une promo ou d'une campagne pour GMC, SOJEBO ou le bureau de Kondengui, même s'il ne dit pas « flyer » (ex. « fais-moi le visuel pour la fête du travail »).
---

# Flyer GMC Assurances

L'utilisateur donne une idée (« bonne semaine », « offre moto », « fermeture le 25 décembre »…).
Tu produis un flyer PNG prêt à publier, au format portrait 4:5.

## Deux styles de cadre

| Cadre | Option | Taille | Description |
|---|---|---|---|
| **Épuré** (par défaut) | `--cadre epure` | 1080×1350 | En-tête blanc (logo + agent + bureau), pied de page marine (WhatsApp, Facebook, TikTok), redessinés proprement en vectoriel. Zone centrale aérée. |
| **Original** | `--cadre original` | 1121×1403 | En-tête et pied de page découpés pixel pour pixel dans `assets/reference-flyer-gmc.png`. Style chargé, avec dégradés et encadrés. Attention : son en-tête porte encore l’ancienne mention « Bureau de Souscription de Kondengui », gravée dans l’image. |

Utilise le cadre **épuré** sauf si l'utilisateur demande « le style d'origine » ou « comme l'ancien flyer ».

**Verrouillé dans les deux cas :** l'en-tête et le pied de page. Ils sont dans `assets/cadre-epure/` et
`assets/*.png`, et `scripts/render.js` les ajoute toujours **par-dessus** la zone centrale.
Ne les modifie pas, ne les recopie pas dans la zone centrale et ne les génère pas avec une IA d'images.
C'est ce qui garantit une identité constante d'un flyer à l'autre.

Ces informations ne doivent jamais varier : GMC ASSURANCES S.A., Agent général SOJEBO ASSUR SARL,
Bureau de Souscription Kondengui, Téléphone/WhatsApp 695 40 82 24, Facebook « GMC Assurance S.A Agent général
sojebo ASSUR SARL. Bureau de Souscription Kondengui » (nom exact de la page, à ne pas corriger), TikTok @manicperl.

**Libre :** toute la zone centrale (titre, textes, photo, mise en page). Elle change à chaque flyer.

## Principes de mise en page (style épuré)

Pense comme un graphiste : un flyer qui se lit en 3 secondes sur un téléphone.
1. **Un seul message.** Un titre court (2 à 4 mots, sur 2 lignes au maximum). Le mot-clé passe en rouge avec `<em>`.
2. **Trois niveaux de texte, pas plus :** sur-titre (petites capitales rouges) → titre (très grand, marine) →
   texte (1 à 2 phrases, 25 mots maximum). Un bouton ou une courte liste est possible, mais pas les deux.
3. **Une seule photo**, grande, sans texte posé dessus. Le texte vit sur le blanc.
4. **Du vide.** Les marges de 56 à 80 px et les espaces entre les blocs font le côté « professionnel ».
   Si l'espace semble vide, agrandis le titre ou la photo plutôt que d'ajouter un bloc.
5. **Couleurs :** blanc (dominant), marine `#0F2A5C` pour les textes, rouge `#E30613` pour un seul accent
   (mot-clé, trait, bouton). Pas de dégradé, d'ombre portée lourde, de contour ou de clip-art.
6. **Police :** Poppins (déjà chargée). Titre en ExtraBold droit, texte en Medium, jamais moins de 19 px.

## Déroulé

### 1. Comprendre la demande
Repère l'objectif (vœux, annonce pratique, offre, sensibilisation), la date ou l'occasion, le public visé
et les informations factuelles. S'il manque une information indispensable, pose une seule question courte.
N'invente jamais de prix, de taux, de garanties ou de conditions : un flyer d'assureur engage l'entreprise.

### 2. Proposer, puis attendre la validation
Présente en une fois : le sur-titre, le titre (avec le mot en rouge), le texte, le bouton ou la liste
éventuels, le modèle choisi et une phrase décrivant la photo. Attends l'accord de l'utilisateur avant de
générer la photo.
**Pourquoi :** une photo IA coûte des crédits, alors qu'un texte se corrige gratuitement.

Règles d'écriture :
- Français impeccable, accents compris (« Quelle que soit », pas « Quelque soit »). Ton chaleureux et sobre.
- Noms exacts : « GMC ASSURANCES S.A. », « SOJEBO ASSUR SARL », « Bureau de Souscription Kondengui ».
- Le téléphone, Facebook et TikTok sont déjà dans le pied de page : inutile de les répéter.

### 3. Obtenir la photo
- Si l'utilisateur fournit une photo, utilise-la.
- Sinon, génère-la avec l'outil de génération d'images disponible dans la session. Une seule génération à la
  fois, sans relance automatique : chaque génération est facturée.
- Sans outil d'image disponible, utilise le modèle **E3 typographique** ou demande une photo.

Guide pour le prompt :
- Photo réaliste de qualité publicitaire, lumière naturelle douce, arrière-plan simple et légèrement flou.
- Contexte camerounais (Yaoundé) et personnes d'Afrique centrale. Un conseiller GMC porte une tenue bleu marine.
- Tons en accord avec la charte (marine, rouge, blanc), sans couleurs criardes.
- **Aucun texte, logo, plaque lisible ni filigrane** dans l'image.
- Cadrage : E1 → **portrait vertical** (ratio 1:2, sujet centré, tête dans le tiers supérieur) ;
  E2 → **paysage** (ratio 2:1, sujet centré).
- Pour une occasion (Noël, fête du Travail, rentrée…), mets le contexte **dans la photo** par un décor discret.

### 4. Écrire la zone centrale
Copie le modèle le plus proche vers un fichier de travail (`milieu.html`), puis adapte-le.

| Modèle (`assets/modeles-epure/`) | Usage |
|---|---|
| `E1-portrait.html` | Vœux, messages de marque : photo verticale à droite, texte à gauche |
| `E2-photo-haut.html` | Offre, produit, campagne : grande photo en haut, texte centré + bouton |
| `E3-typographique.html` | Info pratique (horaires, fermeture, documents) ou absence de photo |
| `E4-affiche-marque.html` | Publicité de marque haut de gamme : titre géant + motif route, sans photo |

Les composants sont dans `assets/modeles-epure/style-epure.css` (garde la ligne `<link>` du modèle) :
`.ep-surtitre`, `.ep-titre` (+ `<em>` en rouge), `.ep-trait`, `.ep-texte`, `.ep-signature`, `.ep-bouton`,
`.ep-puces`, `.ep-photo`.

Contraintes techniques (cadre épuré) :
- Le fragment est inséré dans un conteneur absolu de 1080×1350 px. Positionne les blocs en `position:absolute`.
- **L'en-tête occupe y = 0 à 170 et le pied de page y = 1170 à 1350.** Le texte reste entre y = 190 et y = 1150.
  La photo peut aller de 170 à 1170.
- La photo s'insère avec `{{PHOTO}}`.

Pour le cadre **original** : modèles dans `assets/modeles/` (A, B, C), composants dans `assets/gmc.css`,
icônes dans `assets/icones/`, zone de texte entre y = 190 et y = 1200 sur 1121×1403.

### 5. Générer et contrôler
```bash
node <chemin-skill>/scripts/render.js --milieu milieu.html --photo photo.jpg --sortie flyer-gmc-AAAA-MM-JJ-sujet.png
```
Options : `--cadre original` pour l'ancien style, `--jpg` pour un fichier plus léger. `--photo` est inutile si
le fragment n'utilise pas `{{PHOTO}}`.

- Code 0 : contrôles automatiques OK.
- Code 2 : le script liste les problèmes (texte sous l'en-tête ou le pied, texte coupé, image manquante).
  Corrige et relance.
- Ensuite, **regarde toujours l'image produite**. Vérifie l'équilibre des blancs, le cadrage de la photo
  (visage non coupé), la lisibilité et l'absence de chevauchement. Ajuste et relance si besoin.

Prérequis : Node.js et Playwright (`npm i playwright && npx playwright install chromium`).

### 6. Livrer
Envoie le PNG avec une ligne de résumé (titre et modèle). Propose une variante seulement si une alternative
évidente existe, par exemple l'autre modèle ou un autre cadrage.
