import numpy as np
from abc import ABC, abstractmethod
import matplotlib.pyplot as plt

"""class Forme(ABC):
    @abstractmethod
    def aire(self):
        pass

class Rectangle(Forme):
    def __init__(self, l, h):
        self.l = l
        self.h = h

    def aire(self):
        return self.l * self.h

#forme = Forme() -> renvoie erreur car on en peut pas instancier une classe abstraite contrairement à une classe classique
r = Rectangle(3, 4) #ici ca marche car classe classique

class Billard(ABC):
    @abstractmethod
    def equation_des_bords(x,y): #en cartésien on peut définir à la fois un billard rectangulaire ou circulaire/elliptique via leurs équations
        pass

    @abstractmethod
    def prochaine_collision(self, s, gamma, v_normalise): #on cherche la prochaine collision en Pi+1 à partir du point Pi et de la direction du vecteur vitesse (c'esst juste v_normalisé)
        pass

    @abstractmethod
    def trajectoire(s, gamma): #on récupère touts les points de collisions -> on plot ça
        pass

    @abstractmethod
    def espace_des_phases():


def reflexion(direction, normale):
    return direction - 2*np.dot(direction,normale)* normale
"""

def normalise(v):
    return v/np.linalg.norm(v)

class SegmentMur:
    def __init__(self, debut, fin, normale_interieure): #prend les deux extrémités du segment et une indication de quel cote est l'intérieur
        """
        debut, fin       : extrémités du segment (sens trigonométrique pour le bord)
        normale_interieure: direction approximative vers l'intérieur (sera normalisée)
        """
        self.debut = np.array(debut, dtype=float)
        self.fin   = np.array(fin,   dtype=float)#stocke les deux points en tableaux numpy -> on pourra faire de l'algebre vectorielle dessus
        self._normale  = normalise(np.array(normale_interieure, dtype=float)) #Normalise la normale
        seg = self.fin - self.debut #vecteur du segment

        self._tangente = normalise(seg) #pour un segment la tangente c'est lui même
        self.longueur  = np.linalg.norm(seg)
        self._s_debut  = 0.0  # renseigné par la fonction de construction du billard quand tous les segments seronts assemblés

    def s_debut(self, s):
        self._s_debut = s #méthode pour définir à partir de quelle valeur de s commence ce segment

    # Intersection rayon / segment
    def intersection(self, pos, direction):
        d = self.fin - self.debut #vecteur du segment
        A = np.array([[direction[0], -d[0]],
                      [direction[1], -d[1]]])
        b = self.debut - pos

        try :
            t, u = np.linalg.solve(A, b) #on cherche t et u tels que pos+t*dir = debut + u*d -> t*dir - u*d = debut - pos -> d'où les matrices A et b
        except :
            return None,None #pour que ca marche même si la balle va parallelement au segment -> pas de solution

        if t > 1e-10 and -1e-10 <= u <= 1 + 1e-10: # on met des marges pour être sur de pas rater le segment et il y a intersection si t> et 0<u<1
            return t, pos + t * direction
        return None, None

    def normale(self, point):
        return self._normale.copy()

    def tangente(self, point):
        return self._tangente.copy()

    def abscisse_curviligne(self, point):
        return self._s_debut + np.dot(point - self.debut, self._tangente) #s + u en gros


#on définit d'abord l'arc de cercle car par la suite on aura un paramètre oméga, créer des segments de droite/cercle permettra par la suite d'être beaucoup plus libre dans la construction d'un billard
class CercleMur:
    def __init__(self, centre, rayon, s_offset=0.0, sens_tangente=1):

        self.centre    = np.array(centre, dtype=float)
        self.rayon     = rayon
        self._s_offset = s_offset #décalage de s si le cercle fait partie d'un billard composite
        self._sens     = sens_tangente #±1 selon l'orientation (trigo ou anti-trigo)

    def intersection(self, pos, direction):
        oc = pos - self.centre #vecteur du centre vers la position actuelle de la balle

        a  = np.dot(direction, direction)
        b  = 2 * np.dot(oc, direction)
        c  = np.dot(oc, oc) - self.rayon**2 #On développe |pos + t·dir - centre|² = R² → équation du 2nd degré at² + bt + c = 0.

        disc = b**2 - 4*a*c

        if disc < 0:
            return None, None #discriminant négatif -> pas d'intersection

        sqrt_disc = np.sqrt(disc)
        t_min = None
        for ti in [(-b - sqrt_disc) / (2*a), (-b + sqrt_disc) / (2*a)]:
            if ti > 1e-10:
                if t_min is None or ti < t_min:
                    t_min = ti  #les deux racines correspondent aux deux points d'intersection de la droite avec le cercle (entrée et sortie). On garde le plus petit t strictement positif = le prochain impact devant la balle

        if t_min is None:
            return None, None
        return t_min, pos + t_min * direction #on renvoie soit None soit la valeur du point d'intersection

    def normale(self, point):
        return normalise(self.centre - point)   # Normale intérieure : du bord vers le centre

    def tangente(self, point):
        n = self.normale(point)
        return self._sens * np.array([-n[1], n[0]])  # Rotation de 90° de la normale selon le sens choisi

    def abscisse_curviligne(self, point):
        v = point - self.centre
        theta = np.arctan2(v[1], v[0])
        if theta < 0:
            theta += 2 * np.pi #on se ramène à [0;2pi] pour pouvoir calculer s

        return self._s_offset + self.rayon * theta


#physique générique

def reflexion(direction, normale):
    return direction - np.dot(direction, normale) * normale

def prochain_mur(pos, v, murs): #il nous faut définir une liste des murs pour cela dans la suite du code
    pass

def trajectoire(pos_initiale, direction_initiale, murs, nrebonds):
    pass

#on peut aussi faire une fonction qui va s'occuper de construire notre billard ca peut être fun pour la suite on pourra prendre une suite de segments aléatoires et en faire un billard fermé (en complétant à la fin par un segment)-> il faut que ca soit convexe

def billard_rectangulaire(a,b):
    return murs_rectangle, perim

def billard_circulaire(centre, rayon):
    return murs_circ, perim_circ

def simulateur(murs, perimetre, n_cond, n_rebonds, titre, domaine):
    plt.tight_layout()
    return fig

n_cond = 8
n_reb = 1000

#Billard rectangulaire
a,b=2,3

murs_rectangle,perim = billard_rectangulaire(a,b)

fig_rect = simulateur(murs_rectangle, perim, n_cond=n_cond, n_rebonds=n_reb, titre='Billard rectangulaire', domaine=((0, a), (0, b)))
fig_rect.savefig('billard_rectangulaire.png')

#Billard circulaire
R = 1.0

murs_circ, perim_circ = billard_circulaire([0, 0], R)

fig_circ = simuler_et_afficher(murs_circ, perim_circ,n_cond=N_COND, n_rebonds=N_REBONDS,titre='Billard circulaire',domaine=((-R, R), (-R, R)))
fig_circ.savefig('billard_circulaire.png')


plt.show()


