import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation


# Dimensions du billard : rectangle [0, a] x [0, b]
a = 2.0
b = 1.0

N_BOUNCES = 1000

def normalize(v):
    """Renvoie v normalisé."""
    v = np.array(v, dtype=float)
    n = np.linalg.norm(v)
    if n == 0:
        raise ValueError("Vecteur nul dans normalize.")
    return v / n

def next_collision_rect(pos, vel, a, b, eps=1e-12):
    """
    Calcule le temps jusqu'au prochain impact et la paroi touchée
    pour un billard rectangulaire [0,a]x[0,b].

    pos : (x, y)
    vel : (vx, vy) (supposé normalisé)
    Retourne: t_min, wall
      - t_min > 0 : temps jusqu'à l'impact
      - wall in {"left", "right", "bottom", "top"}
    """
    x, y = pos
    vx, vy = vel

    candidates = []

    # Collision avec x = 0 (paroi gauche)
    if vx < -eps:
        t = -x / vx
        if t > eps:
            y_hit = y + t * vy
            if -eps <= y_hit <= b + eps:
                candidates.append((t, "left"))

    # Collision avec x = a (paroi droite)
    if vx > eps:
        t = (a - x) / vx
        if t > eps:
            y_hit = y + t * vy
            if -eps <= y_hit <= b + eps:
                candidates.append((t, "right"))

    # Collision avec y = 0 (paroi basse)
    if vy < -eps:
        t = -y / vy
        if t > eps:
            x_hit = x + t * vx
            if -eps <= x_hit <= a + eps:
                candidates.append((t, "bottom"))

    # Collision avec y = b (paroi haute)
    if vy > eps:
        t = (b - y) / vy
        if t > eps:
            x_hit = x + t * vx
            if -eps <= x_hit <= a + eps:
                candidates.append((t, "top"))

    if not candidates:
        raise RuntimeError(f"Aucune collision future détectée. pos=({x},{y}), vel=({vx},{vy})")

    # On prend la collision la plus proche
    candidates.sort()
    return candidates[0][0], candidates[0][1]

def reflect(vel, wall):
    """
    Applique la loi de réflexion sur une paroi donnée.
    vel : (vx, vy) supposé normalisé
    wall : "left", "right", "bottom", "top"
    """
    vx, vy = vel
    if wall in ("left", "right"):
        return np.array([-vx, vy])
    elif wall in ("bottom", "top"):
        return np.array([vx, -vy])
    else:
        raise ValueError(f"Paroi inconnue : {wall}")

def boundary_param_and_angle(pos, vel, a, b):
    """
    Convertit un point d'impact + direction (vitesse INCIDENTE, avant réflexion) en :
    - s : abscisse curviligne le long du périmètre (sens trigonométrique)
    - alpha : angle d'incidence par rapport à la tangente locale, en radians,
              dans l'intervalle (0, pi).
              alpha = 0  → rasant dans le sens du contour
              alpha = pi → rasant dans le sens opposé

    Convention pour s (périmètre L = 2(a+b)) :
    - on part de (0,0) et on tourne dans le sens trigonométrique :
        côté bas:   (0,0) -> (a,0)      s in [0, a)
        côté droit: (a,0) -> (a,b)      s in [a, a+b)
        côté haut:  (a,b) -> (0,b)      s in [a+b, a+b+a)
        côté gauche:(0,b) -> (0,0)      s in [2a+b, 2(a+b))
    """
    x, y = pos
    vx, vy = normalize(vel)
    L = 2*(a + b)

    # Identification du côté
    # On tolère une petite marge numérique
    eps = 1e-9

    if abs(y) < eps and 0 - eps <= x <= a + eps:
        # côté bas, tangente vers +x
        s = x
        tangent = np.array([1.0, 0.0])
        normal = np.array([0.0, 1.0])  # vers l'intérieur
    elif abs(x - a) < eps and 0 - eps <= y <= b + eps:
        # côté droit, tangente vers +y
        s = a + y
        tangent = np.array([0.0, 1.0])
        normal = np.array([-1.0, 0.0])
    elif abs(y - b) < eps and 0 - eps <= x <= a + eps:
        # côté haut, tangente vers -x
        s = a + b + (a - x)
        tangent = np.array([-1.0, 0.0])
        normal = np.array([0.0, -1.0])
    elif abs(x) < eps and 0 - eps <= y <= b + eps:
        # côté gauche, tangente vers -y
        s = 2*a + b + (b - y)
        tangent = np.array([0.0, -1.0])
        normal = np.array([1.0, 0.0])
    else:
        raise RuntimeError(f"Point sur le bord non reconnu: ({x}, {y})")

    # Angle d'incidence dans la convention du sujet : alpha in (0, pi)
    # On utilise la vitesse incidente (avant réflexion).
    # alpha = angle entre -vel (direction d'arrivée inversée) et la tangente.
    # Comme la bille arrive vers la paroi, la composante normale de vel
    # est négative (dirigée vers l'extérieur en sens de la normale intérieure).
    # On projette vel sur (tangent, normal_interieur) :
    t_comp = np.dot(vel, tangent)
    n_comp = np.dot(vel, normal)      # < 0 pour une bille arrivant sur la paroi

    # alpha = pi - arctan2(|n_comp|, t_comp) n'est pas correct en général.
    # La bonne formule : alpha = arctan2(-n_comp, t_comp) car -n_comp > 0.
    # Cela donne un angle dans (0, pi) quand la bille arrive sur la paroi.
    alpha = np.arctan2(-n_comp, t_comp)

    # Sécurité : ramener dans (0, pi) si arrondi numérique
    if alpha < 0:
        alpha += np.pi
    if alpha > np.pi:
        alpha -= np.pi

    # Ramener s dans [0, L)
    s = s % L

    return s, alpha


# =========================
# Simulation principale
# =========================

def simulate_billiard_rect(x0, y0, theta0, a, b, n_bounces):
    """
    Simule une trajectoire de billard rectangulaire.

    (x0, y0) : position initiale dans le domaine (pas forcément sur le bord)
    theta0   : angle initial par rapport à l'axe x (0 = vers +x)
    Retourne :
      - xs, ys : listes des positions (y compris rebonds)
      - s_list, theta_list : section de Poincaré (abscisse curviligne, angle d'incidence)
    """
    # Vecteur vitesse initial (norme 1)
    vel = np.array([np.cos(theta0), np.sin(theta0)], dtype=float)
    vel = normalize(vel)

    pos = np.array([x0, y0], dtype=float)

    xs = [pos[0]]
    ys = [pos[1]]
    s_list = []
    theta_list = []

    # Avant de jouer le premier rebond, il peut être plus simple de
    # "projeter" la bille sur le bord, mais ici on suppose x0,y0 déjà
    # dans le domaine et on laisse le premier "next_collision_rect" faire le travail.

    for _ in range(n_bounces):
        # Trouver la prochaine collision
        t, wall = next_collision_rect(pos, vel, a, b)
        # Avancer jusqu'au point d'impact
        pos = pos + t * vel
        # Forcer la coordonnée exacte sur la paroi touchée (évite la dérive flottante)
        if wall == "left":
            pos[0] = 0.0
        elif wall == "right":
            pos[0] = a
        elif wall == "bottom":
            pos[1] = 0.0
        elif wall == "top":
            pos[1] = b

        # Sauvegarder la position
        xs.append(pos[0])
        ys.append(pos[1])

        # Calculer (s, theta) à cet impact
        s, theta = boundary_param_and_angle(pos, vel, a, b)
        s_list.append(s)
        theta_list.append(theta)

        # Réfléchir la vitesse
        vel = reflect(vel, wall)
        vel = normalize(vel)

    return np.array(xs), np.array(ys), np.array(s_list), np.array(theta_list)


# =========================
# Tracés
# =========================

def plot_trajectoire_rect(xs, ys, a, b, title="Trajectoire dans le billard rectangulaire"):
    """Trace la trajectoire de la bille dans le billard rectangulaire."""
    fig, ax = plt.subplots(1, 1, figsize=(8, 4))
    # Contour du billard
    rect = plt.Rectangle((0, 0), a, b, fill=False, edgecolor='black', linewidth=2)
    ax.add_patch(rect)
    # Trajectoire
    ax.plot(xs, ys, '-', linewidth=0.5, color='blue')
    ax.set_xlim(-0.1, a + 0.1)
    ax.set_ylim(-0.1, b + 0.1)
    ax.set_aspect('equal')
    ax.set_xlabel('x')
    ax.set_ylabel('y')
    ax.set_title(title)
    plt.tight_layout()
    return fig, ax


def plot_poincare_rect(s_list, theta_list, a, b, **kwargs):
    """Trace la section de Poincaré (s, alpha) pour un billard rectangulaire."""
    L = 2*(a + b)
    fig, ax = plt.subplots(1, 1, figsize=(8, 5))
    ax.scatter(s_list, theta_list, s=0.5, **kwargs)
    ax.set_xlim(0, L)
    ax.set_ylim(0, np.pi)
    ax.set_xlabel('Abscisse curviligne s')
    ax.set_ylabel(r"Angle d'incidence $\alpha$ (rad)")
    ax.set_title('Section de Poincaré — Billard rectangulaire')
    plt.tight_layout()
    return fig, ax


# =========================
# Vérification analytique
# =========================

def verifier_periodicite_rect(a, b, n_bounces=200):
    """
    Vérifie que les trajectoires sont périodiques ssi tan(gamma) = (p/q)*(a/b).
    Trace un cas périodique et un cas dense côte à côte.
    """
    # Cas périodique : tan(gamma) = (1/1)*(a/b) → gamma = arctan(a/b)
    gamma_per = np.arctan2(1 * a, 1 * b)  # pente = a/b → p=1, q=1
    # Cas dense : angle irrationnel
    gamma_dense = np.arctan(np.sqrt(2) * a / b)  # sqrt(2) irrationnel

    fig, axes = plt.subplots(2, 2, figsize=(14, 8))

    for col, (gamma, label) in enumerate([
        (gamma_per, 'Périodique (p=1, q=1)'),
        (gamma_dense, r'Dense ($\sqrt{2}$ irrationnel)')
    ]):
        xs, ys, s_list, theta_list = simulate_billiard_rect(
            0.1, 0.1, gamma, a, b, n_bounces
        )
        # Trajectoire
        ax_traj = axes[0, col]
        rect = plt.Rectangle((0, 0), a, b, fill=False, edgecolor='black', linewidth=2)
        ax_traj.add_patch(rect)
        ax_traj.plot(xs, ys, '-', linewidth=0.5, color='blue')
        ax_traj.set_xlim(-0.1, a + 0.1)
        ax_traj.set_ylim(-0.1, b + 0.1)
        ax_traj.set_aspect('equal')
        ax_traj.set_title(f'Trajectoire — {label}')

        # Section de Poincaré
        ax_phase = axes[1, col]
        ax_phase.scatter(s_list, theta_list, s=1, color='blue')
        L = 2*(a + b)
        ax_phase.set_xlim(0, L)
        ax_phase.set_ylim(0, np.pi)
        ax_phase.set_xlabel('s')
        ax_phase.set_ylabel(r'$\alpha$')
        ax_phase.set_title(f'Poincaré — {label}')

    plt.suptitle(f'Vérification : billard {a}×{b}', fontsize=14)
    plt.tight_layout()
    return fig


# =========================
# Échantillonnage de l'espace des phases
# =========================

def echantillonner_espace_phases_rect(a, b, n_s=20, n_alpha=20, n_bounces=300):
    """
    Échantillonne régulièrement l'espace des phases (s0, alpha0) et superpose
    les sections de Poincaré pour identifier les différents types de comportement.

    Le point de départ est placé sur le contour à l'abscisse curviligne s0,
    et la vitesse est lancée avec l'angle alpha0 par rapport à la tangente.
    """
    L = 2*(a + b)
    fig, ax = plt.subplots(1, 1, figsize=(10, 6))

    # Éviter les coins du rectangle en décalant s0
    corners = {0, a, a + b, 2*a + b}
    eps_corner = 0.02
    s0_vals = np.linspace(eps_corner, L - eps_corner, n_s, endpoint=True)
    alpha0_vals = np.linspace(0.05, np.pi - 0.05, n_alpha)

    colors = plt.cm.hsv(np.linspace(0, 1, n_s * n_alpha))

    idx = 0
    for s0 in s0_vals:
        # Convertir s0 en position (x, y) et tangente sur le contour
        x0, y0, tangent, normal = s_to_pos_rect(s0, a, b)
        for alpha0 in alpha0_vals:
            # Vitesse lancée DANS le domaine : composante normale positive (vers l'intérieur)
            vel = np.cos(alpha0) * tangent + np.sin(alpha0) * normal
            vel = normalize(vel)
            # Décaler légèrement dans le domaine pour éviter l'auto-intersection
            x0_off = x0 + 1e-6 * normal[0]
            y0_off = y0 + 1e-6 * normal[1]
            theta0_global = np.arctan2(vel[1], vel[0])

            try:
                xs, ys, s_list, theta_list = simulate_billiard_rect(
                    x0_off, y0_off, theta0_global, a, b, n_bounces
                )
                ax.scatter(s_list, theta_list, s=0.2, color=colors[idx % len(colors)],
                           alpha=0.5)
            except RuntimeError:
                pass  # Trajectoire impossible (coin, rasant…)
            idx += 1

    ax.set_xlim(0, L)
    ax.set_ylim(0, np.pi)
    ax.set_xlabel('Abscisse curviligne s')
    ax.set_ylabel(r"Angle d'incidence $\alpha$ (rad)")
    ax.set_title(f'Espace des phases — Billard rectangulaire {a}×{b}')
    plt.tight_layout()
    return fig, ax


def s_to_pos_rect(s, a, b):
    """
    Convertit une abscisse curviligne s en position (x, y) sur le contour,
    ainsi que la tangente et la normale intérieure en ce point.
    """
    L = 2*(a + b)
    s = s % L

    if s < a:
        # Côté bas
        return s, 0.0, np.array([1.0, 0.0]), np.array([0.0, 1.0])
    elif s < a + b:
        # Côté droit
        return a, s - a, np.array([0.0, 1.0]), np.array([-1.0, 0.0])
    elif s < 2*a + b:
        # Côté haut
        return a - (s - a - b), b, np.array([-1.0, 0.0]), np.array([0.0, -1.0])
    else:
        # Côté gauche
        return 0.0, b - (s - 2*a - b), np.array([0.0, -1.0]), np.array([1.0, 0.0])


# =========================
# Animation
# =========================

def animer_billard_rect(x0, y0, theta0, a, b, n_bounces, interval=100):
    """
    Crée une animation rebond par rebond de la trajectoire dans le billard.
    """
    xs, ys, s_list, theta_list = simulate_billiard_rect(x0, y0, theta0, a, b, n_bounces)

    fig, (ax_traj, ax_phase) = plt.subplots(1, 2, figsize=(14, 5))

    # --- Billard ---
    rect = plt.Rectangle((0, 0), a, b, fill=False, edgecolor='black', linewidth=2)
    ax_traj.add_patch(rect)
    line_traj, = ax_traj.plot([], [], '-', linewidth=0.8, color='blue')
    point_traj, = ax_traj.plot([], [], 'ro', markersize=4)
    ax_traj.set_xlim(-0.1, a + 0.1)
    ax_traj.set_ylim(-0.1, b + 0.1)
    ax_traj.set_aspect('equal')
    ax_traj.set_title('Trajectoire')

    # --- Section de Poincaré ---
    L = 2*(a + b)
    scatter_data_s = []
    scatter_data_t = []
    scat = ax_phase.scatter([], [], s=5, color='red')
    ax_phase.set_xlim(0, L)
    ax_phase.set_ylim(0, np.pi)
    ax_phase.set_xlabel('s')
    ax_phase.set_ylabel(r'$\alpha$')
    ax_phase.set_title('Section de Poincaré')

    def init():
        line_traj.set_data([], [])
        point_traj.set_data([], [])
        scat.set_offsets(np.empty((0, 2)))
        return line_traj, point_traj, scat

    def update(frame):
        # Trajectoire jusqu'au rebond frame
        line_traj.set_data(xs[:frame+2], ys[:frame+2])
        point_traj.set_data([xs[frame+1]], [ys[frame+1]])

        # Point de Poincaré
        if frame < len(s_list):
            scatter_data_s.append(s_list[frame])
            scatter_data_t.append(theta_list[frame])
            offsets = np.column_stack([scatter_data_s, scatter_data_t])
            scat.set_offsets(offsets)

        return line_traj, point_traj, scat

    anim = animation.FuncAnimation(
        fig, update, frames=n_bounces, init_func=init,
        interval=interval, blit=True, repeat=False
    )

    plt.tight_layout()
    return anim


# =========================
# Exécution principale
# =========================

if __name__ == "__main__":
    # --- 1. Trajectoire + Poincaré pour un angle quelconque ---
    theta0 = np.pi / 7  # angle irrationnel → trajectoire dense
    xs, ys, s_list, theta_list = simulate_billiard_rect(0.1, 0.1, theta0, a, b, N_BOUNCES)

    plot_trajectoire_rect(xs, ys, a, b,
                          title=f'Trajectoire (θ₀={theta0:.4f} rad, {N_BOUNCES} rebonds)')
    plot_poincare_rect(s_list, theta_list, a, b, color='blue')

    # --- 2. Vérification périodicité ---
    verifier_periodicite_rect(a, b, n_bounces=200)

    # --- 3. Échantillonnage de l'espace des phases ---
    echantillonner_espace_phases_rect(a, b, n_s=10, n_alpha=10, n_bounces=500)

    # --- 4. Animation (décommenter pour lancer) ---
    # anim = animer_billard_rect(0.1, 0.1, theta0, a, b, n_bounces=50, interval=200)

    plt.show()

# =========================
# Exemple d'utilisation
# =========================

if __name__ == "__main__":
    # Condition initiale : point dans le rectangle, angle générique
    x0 = 0.3 * a
    y0 = 0.4 * b
    theta0 = np.pi * (np.sqrt(2) / 3.0)  # angle un peu irrationnel

    xs, ys, s_list, theta_list = simulate_billiard_rect(
        x0, y0, theta0, a, b, N_BOUNCES
    )

    # --- Tracé de la trajectoire dans le billard ---
    fig, ax = plt.subplots(figsize=(5, 5 * b / a))

    # Rectangle
    rect_x = [0, a, a, 0, 0]
    rect_y = [0, 0, b, b, 0]
    ax.plot(rect_x, rect_y, 'k-')

    # Trajectoire
    ax.plot(xs, ys, '-', color='tab:blue', linewidth=0.8)
    ax.set_aspect('equal', 'box')
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("Trajectoire dans le billard rectangulaire")

    # --- Section de Poincaré (s, theta) ---
    L = 2 * (a + b)

    fig2, ax2 = plt.subplots(figsize=(6, 4))
    ax2.scatter(s_list, theta_list, s=2, color='tab:red')
    ax2.set_xlim(0, L)
    ax2.set_ylim(-np.pi/2, np.pi/2)
    ax2.set_xlabel("Abscisse curviligne s le long du bord")
    ax2.set_ylabel("Angle d'incidence θ (rad)")
    ax2.set_title("Espace des phases (section de Poincaré)")

    plt.tight_layout()
    plt.show()
