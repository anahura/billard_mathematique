import numpy as np
import matplotlib.pyplot as plt
import matplotlib.widgets.slider as slider

a=2
b=3 #paramètres du billard rectangulaire

def normalise(v):
    return v / np.linalg.norm(v)

def mur_suivant(pos, direction):
    """Trouve le mur suivant et le point d'impact."""
    x, y = pos
    dx, dy = direction

    t_values = []

    # Intersection avec mur droite (x=a)
    if dx > 0:
        t = (a - x) / dx
        if t > 1e-10:
            new_y = y + t * dy
            if 0 <= new_y <= b:
                t_values.append((t, 'droite', np.array([a, new_y])))

    # Intersection avec mur gauche (x=0)
    if dx < 0:
        t = -x / dx
        if t > 1e-10:
            new_y = y + t * dy
            if 0 <= new_y <= b:
                t_values.append((t, 'gauche', np.array([0, new_y])))

    # Intersection avec mur haut (y=b)
    if dy > 0:
        t = (b - y) / dy
        if t > 1e-10:
            new_x = x + t * dx
            if 0 <= new_x <= a:
                t_values.append((t, 'haut', np.array([new_x, b])))

    # Intersection avec mur bas (y=0)
    if dy < 0:
        t = -y / dy
        if t > 1e-10:
            new_x = x + t * dx
            if 0 <= new_x <= a:
                t_values.append((t, 'bas', np.array([new_x, 0])))

    if t_values:
        t_min, mur, nouvelle_pos = min(t_values, key=lambda x: x[0])
        return mur, nouvelle_pos
    return None, None

def reflexion(direction, mur):
    if mur in ['gauche', 'droite']:
        return np.array([-direction[0], direction[1]])
    elif mur in ['haut', 'bas']:
        return np.array([direction[0], -direction[1]])

def coordonnees_birkhoff(pos, mur):
    """Convertit (position, mur) en (s, sin(gamma))."""
    x, y = pos

    # Abscisse curviligne s
    if mur == 'bas':
        s = x
        tangente = np.array([1, 0])
    elif mur == 'droite':
        s = a + y
        tangente = np.array([0, 1])
    elif mur == 'haut':
        s = a + b + (a - x)
        tangente = np.array([-1, 0])
    else:  # gauche
        s = 2*a + b + (b - y)
        tangente = np.array([0, -1])

    return s, tangente

def trajectoire(pos_initiale, direction_initiale, n_rebonds):

    pos = np.array(pos_initiale, dtype=float)
    direction = normalise(np.array(direction_initiale, dtype=float))
    traj = [pos.copy()]
    espace_phases = []

    for _ in range(n_rebonds):
        mur, nouvelle_pos = mur_suivant(pos, direction)
        if mur is None:
            break
        pos = nouvelle_pos
        direction = reflexion(direction, mur)
        traj.append(pos.copy())

        # Enregistrer dans l'espace des phases
        s, tangente = coordonnees_birkhoff(pos, mur)
        # cross product en 2D: direction[0]*tangente[1] - direction[1]*tangente[0]
        sin_gamma = abs(direction[0]*tangente[1] - direction[1]*tangente[0])
        espace_phases.append([s, sin_gamma])

    return np.array(traj), np.array(espace_phases)


pos_initiale = [1, 0.5]
direction_initiale = np.array([1, np.pi/np.sqrt(2)]) #on prend une pente irrationnelle pour éviter les trajectoires périodiques simples
n_rebonds = 500
traj, espace_phases = trajectoire(pos_initiale, direction_initiale, n_rebonds)


#on va simuler plusieurs trajectoires pour mieux visualiser l'espace des phases
for _ in range(10):
    pos_initiale = np.random.rand(2) * [a, b]
    direction_initiale = np.random.rand(2) - 0.5
    traj_temp, espace_phases_temp = trajectoire(pos_initiale, direction_initiale, n_rebonds)
    traj = np.vstack((traj, traj_temp))
    espace_phases = np.vstack((espace_phases, espace_phases_temp))

# Afficher l'espace des phases
plt.figure(figsize=(10, 5))

plt.subplot(1, 2, 1)
plt.plot(traj[:, 0], traj[:, 1], marker='o')
plt.xlim(0, a)
plt.ylim(0, b)
plt.title('Trajectoire du billard rectangulaire')
plt.xlabel('x')
plt.ylabel('y')
plt.grid()

plt.subplot(1, 2, 2)

plt.plot(espace_phases[:, 0], espace_phases[:, 1], marker='o', linestyle='')
L = 2 * (a + b)
plt.xlim(0, L)
plt.ylim(0, 1)
plt.title('Espace des phases (Section de Poincaré)')
plt.xlabel('s (abscisse curviligne)')
plt.ylabel('sin(γ)')
plt.grid()

plt.tight_layout()
plt.savefig('espace_des_phases.png')
