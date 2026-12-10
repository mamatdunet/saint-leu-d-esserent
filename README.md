# Saint-Leu-d'Esserent vu du ciel : 1956, 1968, 1981, 1993

Trois survols à basse altitude de l'IGN au-dessus de Saint-Leu-d'Esserent (Oise, 60340), assemblés chacun en une seule image et superposés entre eux et aux vues d'aujourd'hui.

**À voir en ligne : [60340.vercel.app](https://60340.vercel.app)**

| Mosaïque | Mission IGN | Clichés | Détail | Part de la commune couverte |
|---|---|---|---|---|
| 1956 | 1956 CDP 1066, 11 février 1956, 1/5000 | 71 | 12,5 cm par pixel | 84 % |
| 1968 | 1968 CDP 5563, 1/8000 | 32 | 25 cm par pixel | 67 % |
| 1981 | N81000371, une bande le long de l'Oise | 17 | 12,5 cm par pixel | 20 % |
| 1993 | 1993 FR 4989 et FR 4988 P, pendant une crue de l'Oise | 30 | 25 cm par pixel | 67 % |

La page propose :

- un **rideau** à déplacer entre deux images, au choix parmi les trois mosaïques, l'orthophoto actuelle, le plan IGN et l'orthophoto des années 1950 de l'IGN ;
- un mode **transparence** et un mode **une seule image** ;
- une **visite guidée en 15 étapes**, avec une voix off que l'on active par le bouton « Voix » : l'abbatiale en chantier, le centre à reconstruire, l'Oise prise par les glaces, la sucrerie, la gravière devenue base de loisirs, la cité de la centrale, les cratères au-dessus des carrières, la centrale électrique, le triage…

![Les cratères au-dessus des carrières, en 1956 et aujourd'hui](docs/crateres-1956-aujourdhui.jpg)

Ce projet reprend la démarche de [La Ferrière vue du ciel](https://github.com/mamatdunet/laferriere99). Il a été réalisé par Claude (Anthropic) à la demande de Matthieu, le 10 décembre 2026.

- **[DEMARCHE.md](DEMARCHE.md)** : comment les mosaïques ont été fabriquées, ce qui a raté, ce qu'il faut savoir avant de s'en servir.
- **[SOURCES.md](SOURCES.md)** : d'où viennent les textes de la visite, et ce qui reste à faire relire.

## Contenu

| | |
|---|---|
| `index.html` | la visionneuse (Leaflet, sans autre dépendance) |
| `couches.js` | la liste des mosaïques et de leurs tuiles |
| `commune.js` | la limite de la commune (IGN, ADMIN EXPRESS) |
| `visite.js` | les étapes de la visite guidée |
| `audio/` | la voix off, une piste par étape, fabriquée avec ElevenLabs par `fabrication/voix.py` |
| `tiles/1956`, `tiles/1968`, `tiles/1981`, `tiles/1993` | les tuiles des quatre mosaïques (575 Mo en tout) |
| `fabrication/` | les programmes Python qui ont produit les mosaïques |
| `docs/` | les illustrations de DEMARCHE.md |

Les scans d'origine (environ 4 Go) ne sont pas dans le dépôt : ils se retéléchargent depuis l'IGN avec `fabrication/dl.py`.

## Données et crédits

Photographies aériennes, orthophotographies, plan, relief et limites communales : **IGN**, via [Remonter le temps](https://remonterletemps.ign.fr/) et la [Géoplateforme](https://geoservices.ign.fr/), sous licence ouverte Etalab 2.0. Bibliothèque cartographique : [Leaflet](https://leafletjs.com/).
