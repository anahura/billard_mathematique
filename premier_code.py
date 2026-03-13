import numpy as np
import matplotlib.pyplot as plt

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
        t_min, mur, new_pos = min(t_values, key=lambda x: x[0])
        return mur, new_pos
    return None, None

def reflexion(direction, mur):
    if mur in ['gauche', 'droite']:
        return np.array([-direction[0], direction[1]])
    elif mur in ['haut', 'bas']:
        return np.array([direction[0], -direction[1]])

def trajectoire(pos_initiale, direction_initiale, n_rebonds):
    pos = np.array(pos_initiale, dtype=float)
    direction = normalise(np.array(direction_initiale, dtype=float))
    traj = [pos.copy()]

    for _ in range(n_rebonds):
        mur, new_pos = mur_suivant(pos, direction)
        if mur is None:
            break
        pos = new_pos
        direction = reflexion(direction, mur)
        traj.append(pos.copy())

    return np.array(traj)


pos_initiale = [1, 1]
direction_initiale = [1, 2]
n_rebonds = 10000
traj = trajectoire(pos_initiale, direction_initiale, n_rebonds)
plt.plot(traj[:, 0], traj[:, 1], marker='o')
plt.xlim(0, a)
plt.ylim(0, b)
plt.title('Trajectoire du billard rectangulaire')
plt.xlabel('x')
plt.ylabel('y')
plt.grid()
plt.show()  