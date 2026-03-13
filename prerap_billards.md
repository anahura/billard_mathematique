# Prérapport : Billards mathématiques et dynamique de rayons

**Étudiant :** [Ton nom]  
**Projet :** Billards mathématiques – S5/S6 L3 Physique numérique  
**Référent :** Giuliano Orso  
**Date :** 11 mars 2026

---

## 1. Contexte physique et modèle

Un **billard mathématique** est un système dynamique déterministe simple mais riche, formé d'une table délimitée par un contour fermé lisse sur laquelle une bille ponctuelle se déplace à vitesse constante. La dynamique est gouvernée par une **loi de réflexion unique** : l'angle d'incidence égale l'angle de réflexion (optique géométrique). Entre deux rebonds, la trajectoire est rectiligne.

Ce modèle permet d'étudier la **classification des dynamiques** : trajectoires périodiques, orbites régulières (invariantes ou tangentes à caustiques), régimes chaotiques et ergodiques. La nature de la dynamique dépend strictement de la **géométrie** du billard et des **conditions initiales**.

### Réversibilité temporelle

Le billard est un système **réversible** : le passé et le futur d'une trajectoire sont échangeables. Mathématiquement, l'application de Poincaré (rebond n → rebond n+1) est un difféomorphisme symplectique d'un variété de dimension 2 (l'espace des phases).

---

## 2. Espace des phases et section de Poincaré

Pour éviter la complexité du temps continu (où « rien ne se passe » entre rebonds), on étudie la **suite des rebonds** via une **section de Poincaré** discrète.

### Paramétrisation de l'espace des phases

À chaque rebond n, on enregistre deux quantités :

- **Abscisse curviligne** $s_n \in [0, L]$ : position du point d'impact mesurée le long du **contour orienté** (sens trigonométrique). L est la longueur totale du périmètre. L'origine est choisie arbitrairement.

- **Angle d'incidence** $\gamma_n \in [0, \pi]$ : angle entre le **vecteur vitesse entrant** et la **tangente locale** au contour au point d'impact.
  - $\gamma = 0$ : impact rasant dans le sens du contour.
  - $\gamma = \pi/2$ : impact perpendiculaire (normal).
  - $\gamma = \pi$ : rasant dans le sens opposé.

### Espace des phases compact

$$\mathcal{P} = [0, L] \times [0, \pi], \quad \text{avec identification } s=0 \sim s=L$$

C'est un cylindre topologique. Chaque point $(s_n, \gamma_n)$ représente complètement l'état du système après le rebond n.

### Représentation graphique

On trace l'**orbite** dans $\mathcal{P}$, i.e. la suite de points $(s_n, \gamma_n)$. La structure de cette orbite révèle le régime dynamique :

- **Trajectoire périodique** : points répétés à période finie.
- **Orbite stable/régulière** : courbe fermée dans $\mathcal{P}$, souvent due à une caustique (enveloppe invariante).
- **Orbite chaotique** : points remplissant une région 2D non triviale de $\mathcal{P}$.
- **Orbite ergodique** : trajectoire dense qui remplit asymptotiquement l'espace des phases accessible avec densité proportionnelle à la mesure.

---

## 3. Mise en équations : algorithme de rebond

### Géométrie et représentation numérique

On représente le contour comme une union de segments (cas rectangulaire et tronqué) ou d'arcs paramétrés (cercle, ellipse).

Pour une géométrie donnée, on doit calculer numériquement, pour chaque rebond :

1. **Intersection** : Tracer une demi-droite depuis la position précédente dans la direction de vitesse $\vec{v}$. Calculer tous les intersections potentielles avec le contour et garder la plus proche.

2. **Point d'impact** : Coordonnées euclidiennes $(x, y) \in \mathbb{R}^2$ du nouvel impact.

3. **Tangente et normale** : En tout point du contour, calculer le vecteur tangent $\vec{T}$ et normal sortant $\vec{N}$.

4. **Loi de réflexion vectorielle** :
$$\vec{v}_{après} = \vec{v}_{avant} - 2(\vec{v}_{avant} \cdot \vec{N})\vec{N}$$

5. **Abscisse curviligne** : Intégrer la longueur d'arc depuis l'origine du contour jusqu'au point d'impact pour obtenir $s_n$.

6. **Angle d'incidence** : Calculer l'angle entre $\vec{v}_{avant}$ et $\vec{T}$ en radians.

### Pseudo-code général

```
Pour i = 1 à N_rebonds:
  1. Trouver intersection demi-droite(position, v) ∩ contour
  2. Mettre à jour position = point d'impact
  3. Calculer T, N au point d'impact
  4. Appliquer formule réflexion: v = v - 2(v·N)N
  5. Calculer s = abscisse curviligne
  6. Calculer γ = angle(v, T)
  7. Enregistrer (s, γ) dans espace des phases
```

---

## 4. Billards de référence et propriétés théoriques attendues

### 4.1 Billard rectangulaire ($a \times b$)

**Propriété** : Une trajectoire est périodique ⟺ la pente $\tan\gamma = \frac{p}{q} \cdot \frac{a}{b}$ avec $p, q \in \mathbb{Z}$.

Sinon, la trajectoire est **infinie et dense** : elle passe arbitrairement près de tout point du rectangle.

**À vérifier numériquement** :
- Lancer des trajectoires à pentes rationnelles et irrationnelles.
- Confirmer périodicité vs densité.
- Regarder la structure de l'espace des phases (cas très spécial : feuillage simple).

### 4.2 Billard circulaire (rayon $R$)

**Propriété clé** : L'angle d'incidence $\gamma$ est **constant** le long de toute trajectoire.

**Conséquences** :
- Trajectoire fermée ⟺ $\gamma = \frac{p}{q}\pi$ (périodicité q).
- Sinon, trajectoire **dense** dans un anneau limité par la **caustique circulaire** $r = R\cos\gamma$.

**À vérifier numériquement** :
- Confirmer invariance de $\gamma$.
- Identifier les caustiques.
- Comparer orbites théoriques et numériques dans $\mathcal{P}$.

### 4.3 Billard circulaire tronqué (système mixte, $0 < w < 1$)

**Géométrie** : Disque de rayon $R$ avec segment vertical (troncature) à distance $wR$ de l'extrémité gauche.

**Dynamique par régime** :
- **$w = 1$ ou $w = 2$** : Semblable à cercle/demi-cercle (régulier).
- **$1 < w < 2$** : Chaos global et ergodicité.
- **$0 < w < 1$** : **Système mixte** – Coexistence d'îlots de stabilité (courbes fermées, caustiques) et de « mers chaotiques » explorant partiellement $\mathcal{P}$.

**Richesse du système** : La structure de l'espace des phases varie qualitativement avec $w$, contrairement aux cas chaotiques purs.

**À vérifier numériquement** :
- Échantillonner densément $(s_0, \gamma_0)$ et lancer trajets de $N \sim 1000$ rebonds.
- Construire diagrammes de phase pour plusieurs valeurs de $w \in [0.4, 0.9]$.
- Identifier graphiquement régions régulières vs chaotiques.

### 4.4 Billard elliptique

**Propriétés** :
- Trajectoires par les foyers → tangentes à **caustique elliptique** ou **hyperbolique** selon intersection avec grand axe.
- Existence de trajectoires périodiques (propriété des billards convexes).

**Défi technique** : Pas de formule fermée pour abscisse curviligne sur ellipse → **intégration numérique** ou **intégrales elliptiques incomplètes** (`scipy.special.ellipeinc`).

### 4.5 Billard de Sinai (carré + disque intérieur)

**Résultat de Sinai (1963)** : Toute trajectoire qui intercepte le disque central est **ergodique**.

**À vérifier numériquement** :
- Trajectoires évitant l'obstacle : régulières (régions de caustiques) ou partiellement chaotiques.
- Trajectoires touchant l'obstacle : ergodiques (nuage chaotique dense dans $\mathcal{P}$).

---

## 5. Plan de développement numérique

### Phase 1 : Infrastructure générique
- Classe `Billard` abstraite avec méthodes :
  - `intersection(position, direction)` 
  - `tangent_normal(point)`
  - `arclength(point)`
  - `reflect(velocity, normal)`
- Classe `Trajectory` pour générer orbites dans $\mathcal{P}$.

### Phase 2 : Billards simples
- Implémentation `BillardRectangle`, `BillardCircle`.
- Génération des diagrammes de phase.
- Vérification des propriétés théoriques (périodicité, densité, caustiques).

### Phase 3 : Billard tronqué et système mixte
- Implémentation `BillardTruncatedCircle` (gestion segment + arc).
- Balayage systématique de $\mathcal{P}$ pour différents $w$.
- Animation trajectoires (rebond par rebond).

### Phase 4 : Extensions
- `BillardEllipse` avec calcul abscisse curviligne (intégration numérique ou `ellipeinc`).
- `BillardSinai` (double bord).
- Analyse statistique des régions régulières vs chaotiques.

---

## 6. Conclusion préliminaire

Le projet repose sur une compréhension claire de la **dynamique discrète via section de Poincaré**, la maîtrise des **algorithmes géométriques** (intersection, réflexion), et la **visualisation** de phénomènes riches (bifurcations régulier → chaotique, ergodicité). 

Les billards offrent un **laboratoire de physique numérique** idéal pour explorer le lien entre **géométrie → dynamique**, avec applications en optique (fibres, cavités), mécanique (caos), et mathématiques (systèmes intégrables vs chaotiques).

---

## Bibliographie

[Alvarez & Yoccoz 2017] A. Alvarez et J-C. Yoccoz, *Systèmes dynamiques et billards*, Images des mathématiques, 2017.  
https://images-des-maths.pages.math.cnrs.fr/freeze/Systemes-dynamiques-et-billards.html

[Cossettini et al. 2010] A. Cossettini, F. Gustave, M. Monloubou, *Jouer avec des Billards Optiques*, Rapport de stage, 2010.  
http://physique.unice.fr/sem6/2009-2010/PagesWeb/Billard/dossier_final.pdf

[Sinai 1963] Y. G. Sinai, *On the foundations of the ergodic hypothesis for a dynamical system of statistical mechanics*, Dokl. Akad. Nauk SSSR, 1963.
