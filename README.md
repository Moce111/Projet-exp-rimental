# Perception des notes de musique chez des auditeurs francophones

Projet expérimental de sciences cognitives : réplication adaptée de
Liang et al. (2025), suivie d'une extension sur la **distance perçue entre deux notes**.

- **Passer l'expérience** (navigateur, ~7 min, casque conseillé) : [ouvrir l'expérience](./web/)
- **Version courte** (expérience 3 seule, ~3 min, ordre aléatoire) : [ouvrir la version courte](./web/court/)
- **Données anonymisées** : [`data/donnees_anonymisees.csv`](./data/donnees_anonymisees.csv)
- **Analyse reproductible** : [`analysis/analyse.py`](./analysis/analyse.py), résultats bruts dans [`analysis/resultats.txt`](./analysis/resultats.txt)
- **Installation et lancement** : [INSTALLATION.md](./INSTALLATION.md)

## En bref

38 personnes francophones ont passé en ligne trois tâches auditives : dire si deux notes sont
identiques ou différentes, classer des sons intermédiaires entre deux notes (do/ré ou la/si),
puis noter de 1 à 5 la distance entre deux notes.

- **Discrimination (exp. 1 et 2a) :** les performances sont presque au plafond (93 à 98 %
  de bonnes réponses). L'effet de l'intervalle et la perception catégorielle décrits par
  l'article ne se retrouvent pas.
- **Identification (exp. 2b) :** la frontière entre les deux notes se situe près du milieu du
  continuum, mais le passage de l'une à l'autre est progressif plutôt que catégoriel.
- **Distance (exp. 3) :** la distance perçue augmente nettement avec l'intervalle, et l'octave
  est jugée la plus éloignée. Une erreur de programmation (essais non mélangés) empêche
  cependant de distinguer cet effet d'un effet de l'ordre de passage.
- **Limites :** l'échantillon, composé à 79 % de musiciens et passé surtout sur téléphone,
  ne permet pas de comparer francophones et sinophones.

## 1. Contexte et question

Liang et al. (2025) ont étudié la perception des notes de musique chez des **non-musiciens de
langue maternelle mandarin**, une langue tonale où la hauteur de la voix change le sens des mots.

- **Expérience 1 de l'article :** plus deux notes sont proches, plus il est difficile de dire
  qu'elles sont différentes. Les secondes sont les plus difficiles (87 % de réussite).
- **Expérience 2 de l'article :** sur un continuum de 9 sons entre do et ré, ou entre la et si,
  les participants montrent une perception plus catégorielle pour do–ré que pour la–si.

Les auteurs suggèrent de comparer ces résultats avec des locuteurs d'une langue non tonale.
D'où ma question : **retrouve-t-on ces effets chez des auditeurs francophones ?**

Mon hypothèse de départ était que les francophones, sans l'entraînement à la hauteur que donne
une langue tonale, discrimineraient moins bien les petits intervalles et catégoriseraient moins
nettement.

J'ai ajouté une **troisième expérience**, qui demande d'estimer intuitivement la distance entre
deux notes sans aucune notion de solfège. Elle vise à voir si cette distance subjective suit la
taille réelle de l'intervalle, et comment elle traite l'octave, que la théorie musicale considère
comme très « proche ».

## 2. Méthode

### Participants

L'expérience a été diffusée en ligne en novembre 2026. Sur 52 identifiants reçus, **38 sessions
complètes** sont analysées. Les autres ont été écartées : sessions abandonnées, doublons et une
session de test.

| | Effectif |
|---|---|
| Français langue maternelle | 36 (2 inconnus) |
| Musique pratiquée pendant au moins 3 ans | 30 |
| Pas ou peu de pratique musicale | 6 |
| Profil inconnu (première version, sans questionnaire) | 2 |
| Passation sur téléphone / ordinateur / inconnu | 25 / 11 / 2 |
| Continuum do–ré / la–si | 17 / 21 |

Les identifiants ont été remplacés par des codes P01 à P38, et l'heure et le navigateur ont été
supprimés ([`analysis/anonymiser.py`](./analysis/anonymiser.py)).

### Matériel et procédure

L'expérience est un site web statique en HTML et JavaScript ([`web/`](./web/)). Elle fonctionne
sur ordinateur et sur téléphone, avec le clavier ou des boutons tactiles.

Les sons sont synthétisés par le navigateur (Web Audio). Ce sont des ondes triangulaires de
600 ms avec une décroissance du volume, sur les fréquences exactes de l'article. Les réponses
étaient envoyées vers un Google Sheet.

| Étape | Tâche | Essais | Temps de réponse max. |
|---|---|---|---|
| Questionnaire | instrument, solfège, ≥ 3 ans de musique, langue maternelle, audition | 5 | – |
| Entraînement | même tâche que l'exp. 1, sur le continuum | 6 | 1,5 s |
| Exp. 1 | deux notes de do4 à do5 : identiques ou différentes ? | 30 tirés parmi 112 | 3 s |
| Exp. 2a | deux sons du continuum (pas 1-3, 3-5, 5-7, 7-9) : identiques ou différents ? | 30 tirés parmi 80 | 3 s |
| Exp. 2b | un son du continuum : « do » ou « ré » (ou « la » ou « si ») ? | 30 | 5 s |
| Exp. 3 | deux notes séparées de 1, 2, 3, 4, 5, 7 ou 12 demi-tons : distance de 1 à 5 | 21 | illimité |

Chaque participant n'a vu qu'un seul continuum (do–ré ou la–si), tiré au hasard. L'attribution
des touches F et J était aussi contrebalancée au hasard.

### Différences avec l'article

| | Liang et al. (2025) | Ce projet |
|---|---|---|
| Participants | 30 + 60 non-musiciens, mandarin | 38 francophones, en majorité musiciens |
| Passation | laboratoire, E-Prime | en ligne, téléphone ou ordinateur |
| Timbre | piano échantillonné | onde triangulaire synthétique |
| Exp. 1 | 112 essais | 30 essais |
| Exp. 2 | 160 + 180 essais, sons de 1,5 s, deux groupes | 30 + 30 essais, sons de 0,6 s |
| Durée | ~60 min | ~7 min |

Ces simplifications visaient une passation courte en ligne. Elles réduisent fortement la
précision par participant.

### Analyses

Chaque participant n'ayant que quelques essais par condition, l'analyse ne porte pas sur des
moyennes par personne. Tous les essais sont modélisés ensemble, de deux façons :
- des régressions logistiques estimées par **GEE** (équations d'estimation généralisées), qui
  tiennent compte du fait que les essais d'une même personne ne sont pas indépendants ;
- des **modèles mixtes** pour les notes de distance.

Le script [`analysis/analyse.py`](./analysis/analyse.py) produit toutes les figures et tous les
chiffres de ce rapport.

## 3. Résultats

### Expérience 1 : notes identiques ou différentes

![Exp. 1](figures/exp1_discrimination.png)

- **Plafond :** 98,3 % de bonnes réponses sur les paires différentes et 92,7 % sur les paires
  identiques.
- **Secondes :** elles sont un peu moins bien reconnues (96,7 %), mais ni l'effet de la taille de
  l'intervalle (p = 0,13) ni la différence entre secondes et autres intervalles (p = 0,26) ne
  sont significatifs. Les temps de réponse ne dépendent pas non plus de l'intervalle (p = 0,09).
- **Comparaison avec l'article :** la difficulté propre aux secondes (87 % chez Liang et al.)
  n'est pas reproduite. L'octave n'a été présentée que 4 fois au total (voir § 4).

### Expérience 2a : discrimination sur le continuum

![Exp. 2a](figures/exp2_discrimination.png)

- **Performance :** 91 à 98 % de bonnes réponses selon les paires.
- **Pas d'effet catégoriel :** la paire à cheval sur la frontière (D35) n'est pas mieux
  discriminée que les autres (p = 0,50). C'est pourtant la signature attendue d'une perception
  catégorielle, que l'article observait pour do–ré.
- **Continuum :** pas de différence significative entre do–ré et la–si.
- **Appareil :** le seul effet net est celui de l'appareil. Sur ordinateur, on obtient 99,4 % de
  bonnes réponses, contre 92,6 % sur téléphone (p < 0,001).

### Expérience 2b : identification des notes

![Exp. 2b](figures/exp2_identification.png)

- **Frontière :** elle tombe au pas 4,25 pour do–ré et 4,66 pour la–si, près des valeurs de
  l'article (4,25 et 4,77). C'est attendu pour un continuum construit symétriquement entre
  deux notes.
- **Pente :** elle est modérée et identique pour les deux continua (p = 1,00). On ne retrouve
  donc ni l'identification abrupte typique d'une perception catégorielle, ni la différence
  do–ré / la–si de l'article.

### Expérience 3 : distance subjective entre deux notes

![Exp. 3](figures/exp3_distance.png)

| Intervalle (demi-tons) | 1 | 2 | 3 | 4 | 5 | 7 | 12 |
|---|---|---|---|---|---|---|---|
| Distance moyenne (1-5) | 2,10 | 2,74 | 3,28 | 3,37 | 3,62 | 4,20 | 4,76 |

- **Cohérence :** la distance notée augmente avec l'intervalle (Friedman, p < 10⁻³⁰), de façon
  cohérente chez presque tous les participants (rho de Spearman médian = 0,79).
- **Saturation :** la progression suit mieux le logarithme de l'intervalle qu'une droite.
- **Octave :** contrairement à l'idée d'une parenté entre notes à l'octave, l'octave est
  jugée **la plus éloignée** (82 % de « 5 »), nettement plus que la quinte (p < 0,001). La
  consigne intuitive semble donc mesurer l'écart de hauteur brut, pas la parenté musicale.
- **Mais une réserve majeure :** dans cette version, les 21 essais étaient présentés dans le
  même ordre pour tous, du plus petit au plus grand intervalle. Les notes suivent aussi bien le
  rang de l'essai que la taille de l'intervalle, et on ne peut pas exclure que les participants
  aient simplement augmenté leurs notes au fil des essais. Ces résultats sont **compatibles**
  avec un vrai effet de distance, mais ne le démontrent pas.

## 4. Discussion

**Ce que l'on peut dire.** Chez ces auditeurs francophones, majoritairement musiciens, discriminer
deux notes de la gamme est facile, y compris pour les secondes (un ton ou un demi-ton d'écart). L'identification
d'un son entre deux notes est progressive, sans perception catégorielle nette. Les résultats de
Liang et al. ne sont donc pas reproduits. Ce n'est pas surprenant : Burns et Ward (1978),
cités dans l'article, observaient déjà peu de catégorisation chez les auditeurs sans entraînement
spécifique.

**Pourquoi ces résultats ne permettent pas de conclure sur le rôle de la langue.**

- **Pas de groupe de comparaison :** il n'y a pas de groupe sinophone passé avec le même
  programme. Comparer mes chiffres à ceux de l'article mélange l'effet de la langue avec toutes
  les différences de méthode (timbre, matériel, passation en ligne, nombre d'essais).
- **Échantillon de musiciens :** 30 participants sur 38 ont au moins 3 ans de pratique musicale,
  alors que l'article ne testait que des non-musiciens. Les 6 non-musiciens sont trop peu
  nombreux pour une comparaison.
- **Effet plafond :** avec 98 % de réussite, il n'y a plus de marge pour observer un effet de
  l'intervalle.
- **Passation sur téléphone :** les deux tiers des participants ont répondu sur téléphone, avec
  une performance nettement plus faible en discrimination fine.

**Deux erreurs de programmation, découvertes pendant l'analyse.**

1. *Mélange biaisé.* La fonction `shuffle` utilisait `tableau.sort(() => Math.random() - 0.5)`.
   Cette méthode ne produit pas un ordre uniformément aléatoire : les éléments restent près de
   leur position d'origine. Comme les essais « identiques » étaient placés en premier dans la
   liste, les 30 essais tirés de l'exp. 1 contenaient **69 % de paires identiques** au lieu de
   50 %. Une simulation du code d'origine donne 71 %. Conséquences :
   - 4 participants n'ont vu aucune paire différente dans l'exp. 1 ;
   - l'octave n'a été présentée que 4 fois au total ;
   - le nombre d'essais par pas varie dans l'identification.
2. *Ordre fixe dans l'exp. 3.* Les essais n'étaient pas mélangés du tout (voir ci-dessus).

Ces deux erreurs n'invalident pas les tendances observées, mais elles réduisent la précision et
rendent l'exp. 3 non concluante.

## 5. Version corrigée et suite

La version actuelle de [`web/app.js`](./web/app.js) corrige ces problèmes.

- **Mélange :** il utilise maintenant l'algorithme de Fisher-Yates, qui donne un ordre réellement
  aléatoire.
- **Exp. 1 et 2a :** le tirage est équilibré, avec 50 % d'essais identiques et 50 % de
  différents.
- **Exp. 2b :** chaque pas est présenté 3 fois, et 4 fois près de la frontière (pas 4 à 6).
- **Exp. 3 :** l'ordre est aléatoire.
- **Version courte :** la page [`web/court/`](./web/court/) ne contient que l'expérience 3, pour une seconde collecte
  permettant de comparer ordre fixe et ordre aléatoire. Chaque ligne de données indique maintenant la version
  (`v2-complet` ou `v2-court`) et si la personne avait déjà participé.
- **Mode local :** sans Google Sheet configuré, les réponses sont proposées en téléchargement
  CSV à la fin, ce qui permet de faire passer l'expérience hors ligne sur n'importe quel
  ordinateur.

Les données ci-dessus ont été recueillies avec la première version, disponible dans
l'historique Git (commit `eb76ee7`).

Pour répondre vraiment à la question de départ, une prochaine collecte devrait :

- **Groupes :** recruter des non-musiciens, francophones et sinophones, avec le même programme ;
- **Questionnaire :** ajouter une question sur les langues à tons ;
- **Matériel :** imposer l'ordinateur et un casque ;
- **Nombre d'essais :** augmenter les essais par condition, quitte à allonger la passation à
  15-20 minutes.

## 6. Reproduire

**L'expérience.** Ouvrir le lien en haut de page, ou en local :

```bash
python -m http.server 8000 --directory web
# puis ouvrir http://localhost:8000
```

La configuration de l'envoi vers Google Sheets est décrite dans [INSTALLATION.md](./INSTALLATION.md).
Sans cette configuration, l'expérience fonctionne en mode local et propose un CSV à la fin.

**L'analyse** (Python 3.10 ou plus récent) :

```bash
pip install -r analysis/requirements.txt
python analysis/analyse.py          # régénère figures/ et analysis/resultats.txt
```

## Organisation du dépôt

```
web/                     expérience (HTML/JS), publiée par GitHub Pages
google-apps-script/      script qui reçoit les réponses dans Google Sheets
data/                    données anonymisées (une ligne par essai)
analysis/                anonymisation, analyse, résultats chiffrés
figures/                 figures du rapport
main.go, cmd/            version de bureau (Go, goxpyriment), non utilisée pour la collecte
```

## Référence

Liang, J., Zhang, F., Liu, W., Li, Z., Yu, K., Ding, Y., & Wang, R. (2025). Musical pitch
perception and categorization in listeners with no musical training experience: Insights from
Mandarin-speaking non-musicians. *Behavioral Sciences, 15*(1), 30.
<https://doi.org/10.3390/bs15010030>

Burns, E. M., & Ward, W. D. (1978). Categorical perception—phenomenon or epiphenomenon: Evidence
from experiments in the perception of melodic musical intervals. *The Journal of the Acoustical
Society of America, 63*(2), 456–468. <https://doi.org/10.1121/1.381737>
