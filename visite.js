// Visite commentée de Saint-Leu-d'Esserent.
// Une étape par bloc : t titre ; x, y centre de la vue (Lambert-93) ; z zoom (6 = 12,5 cm par pixel) ;
// a image montrée d'abord, b image montrée ensuite ('1956', '1968', '1981', '1993', 'auj', 'plan', 'o50') ;
// txt une phrase par ligne ; zone cercles [x, y, rayon en m, légende] ; lien [texte, adresse] ;
// img l'image montrée pendant chaque phrase, dans l'ordre de txt : elle doit correspondre à ce que dit la voix.
// Les faits d'histoire viennent des documents listés dans SOURCES.md ; le reste se lit sur les images.
window.VISITE=[
{"t":"Février 1956, vu du ciel","x":657500,"y":6902500,"z":1.5,"a":"1956","b":"auj","img":["1956","1956","auj","1956"],"txt":[
 "Le 11 février 1956, un avion de l'IGN remonte la vallée de l'Oise et photographie Saint-Leu-d'Esserent d'assez près pour qu'un pixel représente une dizaine de centimètres au sol.",
 "C'est en plein milieu de la grande vague de froid de février 1956.",
 "La commune compte alors moins de 1 800 habitants ; elle en a plus de 4 600 aujourd'hui.",
 "Les 71 clichés de ce vol ont été assemblés ici en une seule image, puis superposés à trois autres survols, en 1968, en 1981 et en 1993, et à la vue actuelle."]},
{"t":"L'abbatiale en chantier","x":657866,"y":6902192,"z":4.5,"a":"auj","b":"1956","zone":[[657866,6902192,55,"L'abbatiale"]],"lien":["L'église et les bombardements de 1944 (Héritage lupovicien)","https://www.heritagelupovicien.fr/leglise-et-les-bombardements-de-1944/"],"img":["auj","1956","1956","1956","1956"],"txt":[
 "L'église du prieuré clunisien, fondé en 1081, domine la vallée depuis le XIIe siècle.",
 "Le 5 août 1944, une bombe touche le haut de la tour nord : les voûtes du chœur s'effondrent, puis celle de la nef.",
 "La restauration, conduite par l'architecte Jean-Pierre Paquet, dure de 1945 à 1961.",
 "En février 1956, l'église est donc encore en travaux.",
 "Le soleil d'hiver, très bas, allonge les ombres et dessine un à un les arcs-boutants de la nef."]},
{"t":"Un centre à reconstruire","x":657610,"y":6902050,"z":4,"a":"1956","b":"1968","zone":[[657615,6902055,70,"Place de la République"]],"lien":["Exposition de la mairie sur les bombardements (PDF)","https://www.saintleudesserent.fr/userfile/documents/Patrimoine/Expositions/EXPOSITION%20BOMBARDEMENT%202024.pdf"],"img":["1956","1956","1968","1981"],"txt":[
 "À l'été 1944, les bombardements qui visent les carrières touchent quatre bâtiments du bourg sur cinq.",
 "Douze ans plus tard, le cœur de Saint-Leu garde de grands terrains nus, traversés de chemins de fortune.",
 "En 1968, un terrain de sport occupe cet emplacement.",
 "En 1981, la place de la République a pris sa forme actuelle, bordée d'un long immeuble en équerre."]},
{"t":"Le pont neuf et l'Oise prise par les glaces","x":657950,"y":6901700,"z":4.25,"a":"1956","b":"1968","zone":[[657950,6901715,45,"Le pont suspendu"]],"lien":["Histoire du franchissement de l'Oise (Héritage lupovicien)","https://www.heritagelupovicien.fr/histoire-mouvementee-du-franchissement-de-loise-a-saint-leu-desserent/"],"img":["1956","1956","1956","1956","1968","1993","1993"],"txt":[
 "Regardez la rivière : en février 1956, elle est couverte de plaques blanches, brisées et entassées le long des rives.",
 "Ce sont très probablement des glaces : ce mois-là, presque tous les grands cours d'eau de France ont gelé.",
 "Le pont suspendu, lui, n'a que six ans.",
 "Le précédent a eu ses câbles sectionnés en juin 1940 ; pendant dix ans, on a traversé l'Oise en bac, jusqu'à l'inauguration du pont actuel le 29 mai 1950.",
 "En 1968, l'eau est libre et des péniches passent.",
 "Le survol de 1993, lui, tombe en pleine crue : l'Oise est sortie de son lit et recouvre les prés et les jardins des deux rives.",
 "Le pont et la route qui le prolonge restent seuls hors d'eau."]},
{"t":"La sucrerie et le quai","x":658060,"y":6901930,"z":4.25,"a":"1956","b":"1981","zone":[[658090,6901965,75,"La sucrerie"]],"lien":["L'ancienne sucrerie (Héritage lupovicien)","https://www.heritagelupovicien.fr/lancienne-sucrerie/"],"img":["1956","1956","1956","1981"],"txt":[
 "Entre la voie ferrée et l'Oise, les grands toits sont ceux de la sucrerie de betteraves fondée en 1863.",
 "Sinistrée en 1944, elle vient d'être reconstruite quand l'avion passe en 1956.",
 "La fabrication du sucre s'arrête en 1976.",
 "En 1981, des péniches sont amarrées bord à bord le long du quai ; le site est passé à la chimie, qui l'occupe toujours."]},
{"t":"La gare et l'usine de béton","x":657330,"y":6901770,"z":4,"a":"1968","b":"auj","zone":[[657235,6901740,85,"L'usine"],[657597,6901767,40,"La gare"]],"img":["1968","1968","1993","1993","auj"],"txt":[
 "La gare de Saint-Leu est ouverte depuis 1846, sur la première ligne de Paris à Lille.",
 "Juste à l'ouest, une usine : en 1968, sa cour est couverte de pièces rangées en longues files.",
 "En 1993, la cour est toujours encombrée de pièces : l'usine travaille encore.",
 "C'est là que le plan d'urbanisme situe la fabrique d'éléments en béton fermée vers 2010.",
 "La vue actuelle montre ce qui la remplace : un quartier de logements en construction."]},
{"t":"De la gravière à la plage","x":657150,"y":6901150,"z":3,"a":"1968","b":"1956","zone":[[657100,6901130,230,"Le grand plan d'eau"]],"lien":["La base de loisirs (site de la commune)","https://www.saintleudesserent.fr/base-de-loisirs-saint-leu-desserent-oise_fr.html"],"img":["1968","1968","1956","auj","auj"],"txt":[
 "Entre la voie ferrée et l'Oise, on extrait le sable et les graviers de la vallée.",
 "En 1968, le grand plan d'eau est bordé de berges blanches, fraîchement creusées, et d'installations de triage.",
 "En 1956, il était déjà en eau, plus petit ; vous pourrez le vérifier en quittant la visite.",
 "Aujourd'hui, c'est la base de loisirs intercommunale, avec sa plage de sable.",
 "Aucun document consulté ne donne la date de cette reconversion."]},
{"t":"La cité de la centrale","x":656900,"y":6902130,"z":4,"a":"1956","b":"1968","zone":[[656900,6902150,110,"Bas-Mettemont"]],"img":["1956","1956","1956","1956","1968"],"txt":[
 "En 1956, un quartier tout neuf est posé au milieu des jardins et des champs : des maisons jumelées, alignées le long de rues à peine tracées.",
 "À l'ouest, la terre est encore retournée : le chantier n'est pas fini.",
 "C'est la cité du Bas-Mettemont, construite pour le personnel de la centrale électrique.",
 "Entre les recensements de 1954 et de 1962, la population de Saint-Leu passe de 1 794 à 3 048 habitants.",
 "En 1968, les rues se sont refermées et les jardins ont poussé."]},
{"t":"Boissy rattrapé par les lotissements","x":656800,"y":6901950,"z":3.5,"a":"1968","b":"1981","img":["1968","1968","1981","1981","1993","auj"],"txt":[
 "Boissy était un hameau à l'écart, à l'ouest du bourg.",
 "En 1968, des vergers et des champs le séparent encore de la voie ferrée.",
 "En 1981, un lotissement aux rues courbes a rempli l'espace.",
 "La population a encore gagné près de 900 habitants entre 1968 et 1975, avant de se stabiliser.",
 "En 1993, un lotissement de plus, aux toits tout neufs, a pris le dernier pré du côté de la voie ferrée ; au nord, la piste du stade est déjà tracée.",
 "La vue actuelle montre le quartier achevé, avec le collège à côté du stade."]},
{"t":"Les cratères au-dessus des carrières","x":658080,"y":6903130,"z":3.5,"a":"1956","b":"auj","zone":[[658070,6903080,260,"Dessus des Carrières"]],"lien":["Été 1944, Saint-Leu-d'Esserent dans la tourmente (ASAA Picardie)","http://asaapicardie3945.fr/index.php/francais/aviateurs/196-ete-1944-saint-leu-d-esserent-dans-la-tourmente"],"img":["1956","1956","1956","1956","1956","auj"],"txt":[
 "Sous ce coteau s'étendent les carrières souterraines d'où l'on a tiré, pendant des siècles, la pierre de Saint-Leu.",
 "En 1943, l'armée allemande en fait un dépôt de bombes volantes V1.",
 "En juillet et en août 1944, l'aviation britannique le bombarde à plusieurs reprises, avec des centaines d'avions.",
 "Douze ans après, le terrain est toujours criblé : on compte des dizaines d'entonnoirs dans la friche.",
 "Dans les champs voisins, remis en culture, des taches rondes plus claires marquent ceux qui ont été comblés.",
 "Aujourd'hui, le bois a tout recouvert et un camping s'est installé à l'abri des fronts de taille."]},
{"t":"Le Neuillet, des champs marqués","x":657600,"y":6902900,"z":3.75,"a":"1956","b":"auj","img":["1956","1956","auj"],"txt":[
 "À six cents mètres à l'ouest des carrières, les mêmes taches rondes parsèment les labours de 1956.",
 "On peut y voir, sans certitude, la trace d'entonnoirs rebouchés.",
 "Le lotissement du Neuillet occupe aujourd'hui une partie de ces champs, à l'écart du bourg."]},
{"t":"La centrale électrique","x":658900,"y":6903330,"z":3.5,"a":"1956","b":"1968","zone":[[658830,6903290,120,"La centrale"],[659250,6903560,130,"Le parc à charbon"]],"lien":["L'ancienne centrale EDF (Héritage lupovicien)","https://www.heritagelupovicien.fr/lancienne-centrale-edf/"],"img":["1956","1956","1968","1981","1993","auj"],"txt":[
 "Entre le triage et l'Oise, EDF construit de 1952 à 1955 une centrale à charbon de 500 mégawatts, la première de sa série en France.",
 "En février 1956, elle est toute neuve : les abords gardent leurs baraques de chantier, et le premier tas de charbon est là, au bord de l'eau.",
 "En 1968, elle tourne à plein : le parc à charbon a doublé, des réservoirs sont apparus.",
 "Sur la mosaïque de 1981, on devine ses quatre grandes cheminées à leurs ombres ; elles seront abattues en 1986.",
 "En 1993, il n'y a plus ni cheminées ni tas de charbon : il reste de longs bâtiments bas au bord de l'Oise en crue.",
 "La centrale est arrêtée dans les années 1980 ; le bâtiment sert aujourd'hui d'entrepôt national de pièces de rechange à EDF."]},
{"t":"Le triage du Petit-Thérain","x":659150,"y":6904100,"z":3.25,"a":"1956","b":"auj","lien":["Le chemin de fer à Thiverny et au Petit-Thérain (tiverniacus.fr)","https://www.tiverniacus.fr/copie-de-4-7-3-le-chemin-de-fer-2"],"img":["1956","1956","1956","1956"],"txt":[
 "Au nord de la centrale, les voies s'ouvrent en éventail : c'est le triage du Petit-Thérain, né comme gare militaire en octobre 1914.",
 "Bombardé dès mars 1944, il est reconstruit par la SNCF en 1946.",
 "En 1956, les faisceaux sont chargés de wagons ; c'est par ici qu'arrive le charbon de la centrale.",
 "La mosaïque s'arrête net un peu plus haut : c'est le bord de la zone photographiée ce jour-là."]},
{"t":"La carrière du Froid Vent","x":656250,"y":6903190,"z":3,"a":"1956","b":"1968","zone":[[656330,6903230,200,"Le Froid Vent"]],"lien":["La pierre de Saint-Leu (Wikipédia)","https://fr.wikipedia.org/wiki/Pierre_de_Saint-Leu"],"img":["1956","1956","1968","auj","auj"],"txt":[
 "Sur le plateau, à l'ouest, un vallon boisé abrite en 1956 quelques petites carrières à ciel ouvert, que l'on repère à leurs taches blanches.",
 "La pierre de Saint-Leu, un calcaire tendre, a servi à bâtir à Paris et à Versailles depuis le Moyen Âge.",
 "En 1968, les fronts de taille se sont élargis.",
 "Aujourd'hui, la carrière du Froid Vent est la seule encore en activité sur la commune.",
 "Tout autour, les champs en lanières de 1956 ont laissé la place à de grandes parcelles."]},
{"t":"À vous","x":657500,"y":6902500,"z":2,"a":"auj","b":"1956","img":["auj","1956","auj"],"txt":[
 "La visite s'arrête ici, mais les images couvrent bien plus que ces quelques lieux.",
 "Quittez la visite pour déplacer vous-même le rideau entre deux dates, choisir 1956, 1968, 1981 ou 1993, et zoomer jusqu'aux toits.",
 "Les textes ont été écrits à partir de documents publics et de ce que montrent les photos : si vous connaissez Saint-Leu, vous y trouverez sûrement des erreurs à corriger."]}
];
