# A R Rénovation — site vitrine

Site statique (HTML/CSS/JS, sans build) pour A R Rénovation, couvreur dans le Morbihan, qui fait
aussi du nettoyage (dallages, terrasses, maisons, locaux professionnels).

## Le style
Anthracite et panneaux crème, avec un accent sable sur les boutons et les bandeaux. Les titres sont
en capitales étroites et grasses (Oswald), suivis d'une ligne en italique élégant (Cormorant
Garamond) ; le texte est en Inter. Les sections sont numérotées (« 01 / Toiture », « 02 / Entretien »…)
avec de petites étiquettes en capitales espacées. La photo d'ardoises de l'accueil vient d'un de vos
chantiers (`realisations/fond-accueil.jpg`, recadrée depuis `apres.jpg`).

Les polices sont hébergées avec le site (`fonts/`, licence SIL Open Font License) : aucune requête vers
Google Fonts ou un autre service.

## Le logo
Le monogramme AR (la jambe du A s'appuie sur la hampe du R, barre du A couleur sable), suivi de
« RÉNOVATION » en Oswald et de « COUVREUR · MORBIHAN » en Inter. Couleurs : lin `#F3EEE6`,
sable `#D7A46C`, bronze `#8F5B36`, anthracite `#15181B` (les mêmes que le site).

Le monogramme est redessiné en vectoriel à partir de la planche du logo choisi : il reste net à
toutes les tailles. Il figure dans l'en-tête et le pied de page des trois pages, et sert d'icône.
- `logo/monogramme.svg` — le monogramme seul, fond transparent
- `logo/logo-anthracite.png` — version horizontale sur fond anthracite
- `logo/logo-papier.png` — version verticale sur fond papier
- `logo/icone-512.png` — icône carrée (fiche Google, réseaux sociaux)
- `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png` — icônes de l'onglet et de l'écran
  d'accueil du téléphone
- `logo/generer.py` — recrée `monogramme.svg` et `favicon.svg` à partir des mesures du logo

## La page d'accueil
1. **Accueil** : titre, photo d'ardoises assombrie, maison 3D dont l'ardoise se pose rang par rang,
   boutons « Voir la toiture en 3D » et « Demander un devis », trois engagements (devis gratuit,
   garantie décennale, artisan couvreur), appel d'urgence.
2. **Bandeau défilant** : couverture, zinguerie, charpente, isolation, démoussage, nettoyage.
3. **Services** : six services numérotés, chacun avec son devis pré-rempli.
4. **01 / Toiture** : maquette 3D sur fond crème. On choisit la couverture (ardoise, tuile plate,
   tuile romane, bac acier) avec ses échantillons, puis on monte la toiture : « Vue éclatée » ou
   « Toit complet », bouton « Lecture », curseur des couches et boutons 1 à 5 (charpente, isolation,
   écran, couverture, zinguerie). La description de la couche s'affiche dessous, et une fiche
   donne la pente de la maquette, la fixation et le faîtage de la couverture choisie.
5. **02 / Entretien et nettoyage** : simulation 3D du démoussage. On choisit la couverture, puis le
   curseur (ou « Voir le démoussage ») nettoie la toiture du faîtage vers la gouttière, suivi du
   traitement hydrofuge. Puis la méthode en trois temps et les quatre prestations de nettoyage.
6. **03 / Réalisations** : comparatif avant / après à faire glisser, puis quatre chantiers
   (tuiles ; ardoise à Plœmeur, Auray et Lorient), en grille sur ordinateur et en cartes à faire
   glisser sur téléphone. La ville de chaque chantier figure dans sa légende.
7. **04 / Diagnostic express** : le visiteur touche ce qu'il constate, sa demande se rédige toute seule.
8. **05 / Comment ça se passe**, **questions fréquentes** (dont la garantie décennale), bandeau
   « Parlons de votre projet ».
9. **Contact** : téléphone, WhatsApp, e-mail, secteur (basés à Lorient, tout le Morbihan), encadré
   urgence et formulaire. La demande part toute seule par e-mail grâce au service FormSubmit
   (formsubmit.co) ; si l'envoi échoue (pas de réseau, formulaire pas encore activé), le visiteur
   peut l'envoyer en un geste depuis sa messagerie ou WhatsApp. Un champ piège bloque les robots.
   Le site n'enregistre rien.

Sur mobile : menu plein écran, barre fixe « Appeler / Devis gratuit » en bas de l'écran (masquée
quand le formulaire est affiché). La page y est resserrée (environ 11 écrans de haut) : services et
prestations de nettoyage en cartes à faire glisser au doigt, couvertures de la maquette sur une ligne,
étapes en liste compacte, encadré urgence sur une ligne, formulaire sur deux colonnes.

Autres pages : `mentions-legales.html` (éditeur, hébergeur, assurance décennale, médiation, données
personnelles, cookies) et `404.html`, affichée pour toute adresse qui n'existe pas.
La page de tarifs a été retirée ; elle reste dans l'historique du dépôt (commit 21e1f4c) si les prix
doivent être affichés plus tard.

## La 3D
Une maison sur un îlot de pelouse, avec les vraies couleurs des matériaux : charpente en bois,
laine de verre entre les chevrons, écran sous-toiture et contre-liteaux, liteaux, ardoises au
crochet inox, tuiles faîtières scellées au mortier, gouttières en zinc, descentes, souche de
cheminée en brique. Rendu réaliste : lumière de plein jour, ombres douces, tons filmiques, et des
matières en relief calculées dans `textures/` (ardoise, terre cuite, bois, laine de verre, écran,
brique, crépi, dalles, planches, gazon, terre).

Trois scènes, construites seulement à l'approche de leur section : la maison de l'accueil (on la
fait tourner en la faisant glisser), la maquette de la toiture et la simulation du démoussage. Si
l'appareil peine (moins de 26 images par seconde), la 3D baisse d'elle-même sa définition. Avec
l'option « réduire les animations » du système, la maquette s'affiche directement montée et le
bandeau ne défile pas.

Three.js r128 (`three.min.js`, licence MIT) est hébergé avec le site, comme les polices et les images :
aucune requête vers un service extérieur. Sans WebGL ou sans la bibliothèque, la page reste complète :
les couvertures, les couches et leurs descriptions restent consultables, sans les maquettes.

Les matières (environ 1,5 Mo d'images WebP) sont calculées par `textures/generer.py` (Python avec
numpy et Pillow, sans aucune image extérieure). La page ouverte directement depuis le disque
(`file://`) utilise des matières plus simples, dessinées par le navigateur : pour voir le rendu
réaliste en local, passer par `python3 -m http.server`.

## Ajouter vos photos de chantiers
Mettez la photo dans `realisations/`, puis dans `index.html`, section « Réalisations », copiez un
bloc `<figure class="work">` et changez le nom du fichier, le texte de remplacement et la légende.
Le détail est dans `realisations/LISEZMOI.txt`.

## Ajouter vos avis clients
La section « Avis clients » est en place mais masquée tant qu'il n'y a pas de vrais avis. Uniquement
de vrais avis, recopiés mot pour mot : inventer ou modifier un avis est interdit. Dans `index.html`,
pour chaque carte : le texte, le prénom et l'initiale, la ville, le mois et l'année, la note dans
`--note`, puis retirer la classe `is-empty`. Enfin, retirer `hidden` de la section, ajouter un lien
« Avis » dans les menus et mettre les liens de la fiche Google sur les deux boutons du bas.

## Fichiers
- `index.html`, `mentions-legales.html`, `404.html` — les pages
- `styles.css` — le design, commun à toutes les pages (couleurs en tête de fichier)
- `roof3d.js` — les trois scènes 3D
- `three.min.js` — la bibliothèque 3D three.js r128 (licence MIT)
- `script.js` — devis pré-remplis, maquette (couvertures, couches), diagnostic, envoi du formulaire
  (FormSubmit, avec solution de secours), menu mobile
- `fonts/` — les polices et leurs licences
- `textures/` — les matières de la 3D, et `generer.py` qui les calcule
- `realisations/` — vos photos de chantiers
- `logo/`, `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png` — le logo et les icônes
- `og-image.jpg` — image d'aperçu pour le partage du lien
- `outils/archive.py` — prépare le zip à mettre en ligne

## Avant la mise en ligne
Cherchez `À REMPLACER`, `À VÉRIFIER` et `À COMPLÉTER` dans les fichiers HTML :
- `mentions-legales.html` : les coordonnées du médiateur de la consommation (obligatoire pour une
  entreprise qui travaille pour des particuliers)
- engagements affichés (devis gratuit, garantie décennale, artisan couvreur) et textes des
  prestations de nettoyage
- si vous le souhaitez, le nom de l'assureur et le numéro de contrat dans la section « Assurance
  décennale » des mentions légales (ils doivent de toute façon figurer sur chaque devis et facture)
- ville du comparatif en ardoise et du chantier en tuiles ; nature exacte des travaux de Plœmeur et
  de Lorient (légendes déduites des photos, marquées `À VÉRIFIER`)
- une fois le site en ligne : l'adresse complète de `og-image.jpg` dans `og:image`, et `og:url` ;
  l'adresse complète de `logo/icone-512.png` dans `logo` des données structurées
- une fois le site en ligne : faire une demande test depuis le formulaire, puis cliquer sur le lien
  « Activate Form » de l'e-mail envoyé par FormSubmit (regarder aussi dans les spams) ; tant que ce
  n'est pas fait, les visiteurs passent par la solution de secours (e-mail ou WhatsApp)

## Mettre en ligne
`python3 outils/archive.py` prépare `ar-renovation-site.zip` à la racine du dépôt : uniquement les
fichiers du site (pages, styles, scripts, polices, matières, photos affichées, icônes), sans les
outils ni les sources. Le zip n'est pas enregistré dans le dépôt.

Hébergement gratuit sur Cloudflare Pages :
1. Créer un compte sur dash.cloudflare.com.
2. **Workers & Pages** > **Create application** > **Get started** > **Drag and drop your files**.
3. Donner un nom au projet (par exemple `ar-renovation`), déposer le zip, puis **Deploy site**.
4. Le site est en ligne à l'adresse `https://<nom-du-projet>.pages.dev`. Un nom de domaine
   (par exemple `ar-renovation.fr`) peut ensuite y être relié depuis l'onglet **Custom domains**.

Pour une mise à jour : refaire le zip, puis dans le projet, **Create a new deployment**, choisir la
production et déposer le nouveau zip.

## Aperçu local
`python3 -m http.server` puis http://localhost:8000
