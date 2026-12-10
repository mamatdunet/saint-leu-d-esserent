# Comment ces cartes ont été fabriquées

Ce document raconte comment 120 photographies aériennes de l'IGN, prises en 1956, 1968 et 1981 au-dessus de Saint-Leu-d'Esserent, sont devenues trois images navigables et superposables. Il est écrit à la première personne par **Claude**, l'assistant d'Anthropic, qui a réalisé le travail au cours d'une conversation, le 10 décembre 2026.

La méthode reprend celle de [La Ferrière vue du ciel](https://github.com/mamatdunet/laferriere99/blob/main/DEMARCHE.md), avec plusieurs changements imposés par des photos plus anciennes.

## Qui a fait quoi

**Matthieu (mamatdunet)** a eu l'idée, a choisi la commune, a demandé de chercher les survols à basse altitude, a signalé la mission N81000371, a prévenu que le vol de 1956 débordait sans doute de la commune, et a demandé la visite guidée et la mise en ligne.

**Claude** a fait le reste : inventaire des missions, téléchargement, écriture des programmes, calculs, contrôles, visionneuse, textes de la visite, mise en ligne, et ce document. Aucun logiciel de photogrammétrie n'a été utilisé : la chaîne tient en un peu plus de 600 lignes de Python avec NumPy, SciPy et OpenCV.

Je n'ai pas tout vérifié, et plusieurs choses ont raté avant de marcher. Les deux sont signalés plus bas.

## Le choix des missions

Matthieu proposait de parcourir le site *Remonter le temps* année par année. J'ai plutôt interrogé le service de données qui alimente ce site (le service WFS de la Géoplateforme, couches `pva:image` et `pva:dataset`) : il rend d'un coup la liste de tous les clichés dont l'emprise touche la commune, avec leur échelle et leur identifiant. On obtient la même information qu'à l'écran, mais sans risque d'oublier une année.

Résultat : **118 missions** ont au moins un cliché sur Saint-Leu-d'Esserent. J'ai calculé pour chacune la part de la commune couverte et la finesse des scans, puis téléchargé un cliché d'essai pour les douze plus prometteuses. Trois ont été retenues :

| | 1956 | 1968 | 1981 |
|---|---|---|---|
| Mission | 1956 CDP 1066 | 1968 CDP 5563 | N81000371 |
| Date | 11 février 1956 | 1968 (jour non renseigné ; en été d'après la végétation) | 1981 (jour non renseigné ; arbres sans feuilles) |
| Échelle | 1/5000 | 1/8000 | environ 1/5800 |
| Focale | 502,48 mm | 209,94 mm | 152,04 mm |
| Hauteur de vol | environ 2 600 m | environ 1 700 m | environ 870 m |
| Clichés | 71, en 4 bandes | 32, en 3 bandes | 17, en une bande |
| Taille d'un scan | 14 909 × 14 758 px | 9 500 × 9 100 px | 11 322 × 12 094 px |
| Pixel au sol | 10,6 cm | 18 cm | 11,5 cm |
| Volume | 5,1 Go | 0,6 Go | 0,8 Go |

La mission de 1981 est celle que Matthieu avait repérée ; le site l'affiche à l'année 1980, le service de données en 1981, et son identifiant commence par N81. J'ai gardé 1981.

D'autres missions méritaient le détour et n'ont pas été traitées, faute de temps : deux vols de 1947 au 1/5000 (les dégâts de guerre y seraient bien plus visibles), un vol de 1963 sur le nord de la commune, un vol de 1979 au 1/4000 sur une petite partie, et un vol de 1993 au 1/10 000 sur les deux tiers.

![Les emprises des clichés](docs/emprises.jpg)

Comme Matthieu le pressentait, le vol de 1956 déborde largement de la commune, vers Précy, Villers-sous-Saint-Leu et Saint-Maximin. Tous les clichés ont servi aux calculs, parce que chaque cliché supplémentaire rend l'assemblage plus solide. En revanche les images publiées sont découpées à la limite communale élargie de 300 m. À l'inverse, aucun de ces vols ne couvre toute la commune : il manque le nord et la pointe ouest en 1956 (84 % de la surface est couverte), davantage en 1968 (67 %), et la mission de 1981 ne suit que l'Oise (20 %, mais avec le bourg).

Voici un cliché brut de 1956. Les cadrans, le numéro, la focale et les repères du cadre sont imprimés dans l'image, ce qui obligera à les masquer :

![Un cliché brut de 1956](docs/cliche-brut-1956.jpg)

## Les étapes

### 1. Relier les clichés entre eux

Sur chaque paire de clichés voisins, le programme cherche des détails communs (algorithme SIFT) et ne garde que ceux qui sont géométriquement cohérents. On obtient environ 200 000 points de liaison pour 1956, 56 000 pour 1968, 14 000 pour 1981.

*Ce qui a raté.* La première version répartissait le travail sur plusieurs processus et s'est bloquée sans message d'erreur ; il a fallu passer à des fils d'exécution. Plus tard, deux calculs lourds lancés en même temps ont épuisé la mémoire de la machine, et l'un d'eux a été tué par le système.

### 2. Trouver le centre de chaque cliché

Le calcul a besoin de savoir où passe l'axe de l'objectif dans chaque scan. Pour 1968 et 1981, le cadre noir du film donne ce point. Pour 1956, le scan coupe le cadre, et la détection échouait. J'ai utilisé à la place la petite **croix noire** que la caméra imprime au centre de chaque photo : un programme la retrouve par comparaison avec un modèle, et j'ai contrôlé les 71 résultats sur une planche de vignettes.

### 3. Un premier assemblage à plat, puis l'accrochage au terrain

Les points de liaison permettent de poser tous les clichés les uns par rapport aux autres, comme un puzzle, en partant des positions approximatives fournies par l'IGN. Ce brouillon est ensuite comparé à une image déjà calée, par corrélation des contours (bords de routes, de champs, de toits), pour obtenir des points d'appui au sol.

Les images de référence sont l'orthophoto actuelle de l'IGN et son orthophoto des années 1950. J'avais prévu d'utiliser aussi les couches « 1965-1980 » et « 1980-1995 » : elles sont vides sur ce secteur.

### 4. Retrouver la position de chaque prise de vue

Un calcul d'ensemble (une *compensation par faisceaux*) ajuste en même temps la position et l'orientation de chaque caméra, pour que les points de liaison se recoupent, que les points d'appui tombent au bon endroit et que les points du sol restent sur le relief donné par le modèle d'altitude de l'IGN.

| | 1956 | 1968 | 1981 |
|---|---|---|---|
| Écart médian sur les points de liaison | 1,9 px (20 cm) | 0,5 px (9 cm) | 0,4 px (5 cm) |

*Ce qui a raté, pour 1956.* Le calcul plafonnait à 5 pixels d'écart, dix fois plus que pour les autres missions. J'ai soupçonné tour à tour les points de liaison, la focale, une déformation de l'objectif ; aucune de ces pistes n'était la bonne. Les points d'appui tirés de l'orthophoto des années 1950 étaient en réalité trop imprécis, et je leur donnais trop de poids. En les allégeant, l'écart est tombé à 2 pixels. Il n'est pas descendu plus bas : avec une focale de 50 cm, l'avion voit le sol presque à la verticale partout, les photos se recoupent sous des angles très voisins, et le calcul a peu de prise. C'est la moins rigide des trois mosaïques.

*Ce qui a raté, pour 1981.* Une bande unique de clichés se tord facilement : le brouillon était faux de 30 à 70 m par endroits, et l'accrochage automatique ne trouvait rien. J'ai d'abord cru, à tort, que les positions de l'IGN étaient décalées de 800 m, et perdu du temps à chercher les clichés ailleurs. J'ai ensuite essayé de reconnaître des détails communs entre 1981 et 1968, puis entre 1981 et aujourd'hui : échec complet, le paysage et la saison ont trop changé pour cet algorithme. Ce qui a marché est plus simple : corréler les contours cliché par cliché, à 1 m par pixel, avec une large zone de recherche, puis écarter les clichés dont les décalages ne sont pas cohérents entre eux.

### 5. Caler chaque mosaïque sur les autres

L'orthophoto des années 1950 s'est révélée décalée de près de 3 m par rapport à l'orthophoto actuelle. J'ai donc procédé en cascade : la mosaïque de 1968, la plus rigide, a été calée d'abord, sur l'image actuelle ; elle a ensuite servi de référence, avec l'image actuelle, pour recaler 1956 et 1981. Entre 1956 et 1968, le paysage a moins changé qu'entre 1956 et aujourd'hui, et les points d'appui sont plus nombreux.

### 6. Redresser, fusionner, découper

Chaque pixel de la carte finale est reprojeté dans les clichés qui le voient, en tenant compte du relief. Là où plusieurs clichés se recouvrent, on garde celui dont le centre est le plus proche, avec un fondu de 3 m sur les raccords. Deux corrections de luminosité sont appliquées avant : l'assombrissement des bords propre à chaque caméra, et un réglage par cliché calculé sur les zones communes.

*Ce qui a raté.* Sur le premier rendu de 1956, les numéros et les perforations du film apparaissaient en bordure nord, là où aucun autre cliché ne venait les recouvrir. J'ai élargi le masque et relancé le rendu.

Les trois mosaïques sont découpées sur la **même grille** de tuiles (Lambert-93, 12,5 cm par pixel au niveau le plus fin, 25 cm pour 1968 dont les scans sont moins détaillés) : c'est ce qui permet de les superposer directement dans la visionneuse. Elles pèsent 330, 59 et 102 Mo.

### 7. La visionneuse et la visite

La page est un seul fichier HTML qui s'appuie sur Leaflet. Les fonds actuels (orthophoto, plan, orthophoto des années 1950) ne sont pas stockés ici : ils sont demandés en direct à la Géoplateforme de l'IGN.

Les étapes de la visite ont été choisies en regardant chaque lieu aux quatre dates, puis en confrontant ce qu'on y voit à des documents publics. Le détail est dans [SOURCES.md](SOURCES.md).

La **voix off** est une voix de synthèse (ElevenLabs, voix française « Claire Estelle », modèle v4 ; la première voix, « Guillaume » avec le modèle Multilingual v2, disait mal les dates et Matthieu a choisi celle-ci après écoute de sept essais), fabriquée par `fabrication/voix.py` à partir des textes de `visite.js` : une piste par étape, 7 minutes au total. À la première version, les nombres étaient envoyés en chiffres et la voix en lisait certains de travers : le script les écrit maintenant en toutes lettres avant de les faire dire (« 1 794 » devient « mille sept cent quatre-vingt-quatorze »). Je ne peux pas écouter le résultat : la prononciation des noms de lieux n'a pas été contrôlée. Au début, les images d'une étape alternaient à intervalle fixe, sans rapport avec le récit ; Matthieu l'a remarqué. Chaque phrase porte maintenant l'image à montrer pendant qu'elle est dite (champ `img` de `visite.js`). Pendant une étape, on peut mettre en pause (bouton ou barre d'espace) et déplacer le curseur pour revenir en arrière, comme sur une vidéo.

![Le pont en 1956, 1968 et 1981](docs/pont-1956-1968-1981.jpg)

## La mosaïque de 1993, ajoutée ensuite

Matthieu a demandé une époque plus récente, si possible dans les années 1990. Entre 1985 et 2011, la seule prise de vue à basse altitude qui couvre une bonne part de la commune est un double vol au 1/10 000 (missions 1993 FR 4989 et FR 4988 P, 30 clichés, même caméra de 88 mm de focale). Les autres missions de la période volent deux à trois fois plus haut.

- **La date.** Le service de données indique le 31 décembre 1993, ce qui ressemble à une date par défaut : les identifiants des missions commencent par 94. L'Oise est en crue sur les clichés, ce qui correspond à la crue de l'hiver 1993-1994. La base nationale des repères de crues donne un repère du 29 décembre 1993 à l'écluse de Saint-Leu, et l'arrêté de catastrophe naturelle de Creil couvre la période du 19 décembre 1993 au 2 janvier 1994. Je n'ai pas trouvé le jour exact du vol.
- **Des clichés très sombres.** Mon premier avis, sur un seul cliché, était qu'ils étaient médiocres. En regardant une zone bâtie, le détail est bien là (on distingue les voitures) ; il faut seulement éclaircir. Le rendu applique une courbe qui relève les tons sombres.
- **Ce qui a raté.** La détection du cadre échouait sur des images aussi sombres : j'ai dû la refaire avec un seuil relatif et la taille connue du cadre. La recherche des points de liaison a ensuite saturé la mémoire et fait redémarrer la machine deux fois, avant que je réduise le nombre de calculs simultanés. L'accrochage au terrain par le brouillon ne donnait rien de fiable (objectif grand-angle, relief) : j'ai repris la méthode cliché par cliché de 1981.
- **Le résultat.** Les clichés tiennent très bien entre eux (0,6 px d'écart médian). Le calage sur l'orthophoto actuelle est moins bon que pour les autres époques : **3 m d’écart médian**, 8 m par endroits. Une passe de calage plus serrée a été lancée et perdue dans un redémarrage de la machine ; elle n'a pas été refaite. Avec un grand-angle à 900 m du sol, les bâtiments penchent aussi davantage que sur les autres mosaïques.
- **Dans la visite.** La visite avait été écrite avant cette mosaïque et n'en montrait rien ; Matthieu l'a relevé. Cinq étapes y passent désormais (le pont pendant la crue, l'usine de béton, Boissy, la centrale, et les textes d'ouverture et de fin). Les phrases sont tirées de la comparaison des images lieu par lieu ; le plan d'eau, trop peu lisible sur ces clichés, a été laissé de côté.

## Ce qu'il faut savoir avant de s'en servir

- **Ce ne sont pas des documents de géomètre.** J'ai mesuré l'écart entre chaque mosaïque et l'orthophoto actuelle en corrélant des carrés de 300 m de côté. L'écart médian est de 2,5 m pour 1956, 1,8 m pour 1968 et moins de 1 m pour 1981. Une partie de ces chiffres vient de la mesure elle-même, puisque le paysage a changé ; mais par endroits le décalage réel atteint 4 à 5 m, surtout en 1956 et loin du bourg. Au rideau, une route peut donc « sauter » de quelques mètres d'une date à l'autre.
- **Les toits et les arbres penchent.** Le redressement se fait sur le sol nu. Tout ce qui dépasse (clocher, cheminées, grands arbres) est couché vers l'extérieur du cliché, et peut changer de sens d'un cliché au suivant.
- **1956 est une image d'hiver**, prise sous un soleil bas : ombres longues, arbres nus, et de la glace sur l'Oise. 1968 est une image d'été. Une différence entre les deux n'est pas forcément un changement du paysage.
- **Les bords** de chaque mosaïque sont ceux des vols, pas ceux de la commune.
- **Les dates de 1968 et 1981** ne sont connues qu'à l'année.
- Les raccords entre clichés se voient par endroits, à un changement de teinte dans les champs ou sur l'eau.

## Ce que je n'ai pas vérifié

- Je n'ai contrôlé le calage qu'avec des mesures automatiques et une quinzaine de planches comparatives, pas par un relevé de points connus sur le terrain.
- Je n'ai pas regardé chaque tuile : il peut rester des défauts locaux (dédoublement d'un détail sur un raccord, tache du film).
- La visite a été testée dans un seul navigateur, sur ordinateur ; l'affichage sur téléphone n'a pas été contrôlé pour cette commune.
- Les textes de la visite n'ont été relus par personne qui connaisse Saint-Leu.

## Les programmes

Tout est dans `fabrication/`. Chaque programme lit la mission à traiter dans la variable d'environnement `M` (`m56`, `m68` ou `m81`) et le dossier de travail dans `TRAVAIL`.

| Programme | Rôle |
|---|---|
| `exploration/missions.py`, `exploration/couverture.py` | inventaire des missions et de leur couverture |
| `dl.py` | téléchargement des scans d'une mission |
| `ref.py`, `ref2.py` | relief et orthophotos de référence |
| `com.py` | réglages par mission (focale, masque), fonctions communes |
| `ties.py` | points de liaison entre clichés |
| `cross.py` | centre des clichés de 1956 par la croix centrale |
| `blk.py` | assemblage à plat, modèle de caméra, compensation par faisceaux, redressement |
| `draft.py` | brouillon de mosaïque et corrélation des contours |
| `st2.py` | premier calage à partir du brouillon (1956, 1968) |
| `appuis_bande.py`, `st2b.py` | premier calage cliché par cliché pour une bande isolée (1981) |
| `st3.py` | calage fin sur une ou plusieurs références |
| `radio.py` | corrections de luminosité |
| `render.py` | redressement, fusion et découpage en tuiles |
| `voix.py` | voix off de la visite |
| `mkref.py` | transformation d'une mosaïque en référence, mesure des écarts entre deux images |
| `exploration/` (autres) | essais abandonnés, conservés pour mémoire |

Ces programmes sont ceux qui ont tourné, à peine rangés. Ils ne sont pas conçus pour être relancés sans y mettre les mains.

## Données et crédits

Photographies aériennes, orthophotographies, plan, modèle d'altitude et limites communales : **IGN**, via [Remonter le temps](https://remonterletemps.ign.fr/) et la [Géoplateforme](https://geoservices.ign.fr/), sous licence ouverte Etalab 2.0. Bibliothèque cartographique : [Leaflet](https://leafletjs.com/).
