import random
import cv2
import numpy as np

# ==========================================
# 1. CONFIGURATION DES OBSTACLES
# ==========================================
# Dictionnaire contenant les caractéristiques de chaque élément
OBSTACLES_CONFIG = {
    "vide": {"id": 0, "danger": 0, "couleur": (255, 255, 255)},        # Blanc
    "mur": {"id": 1, "danger": -1, "couleur": (0, 0, 0)},             # Noir
    "depart": {"id": 2, "danger": 0, "couleur": (0, 255, 0)},          # Vert
    "arrivee": {"id": 3, "danger": 0, "couleur": (0, 0, 255)},         # Rouge
    "boue": {"id": 4, "danger": 5, "couleur": (42, 100, 180)},         # Marron (Pénalité: 5)
    "piège": {"id": 5, "danger": 20, "couleur": (0, 165, 255)},        # Orange (Pénalité: 20)
}

# ==========================================
# 2. GÉNÉRATEUR DE LABYRINTHE
# ==========================================
def generer_labyrinthe(largeur, hauteur, config_obstacles):
    """
    Génère une matrice de labyrinthe parfaite avec des chemins,
    des murs et injecte aléatoirement des obstacles franchissables.
    """
    # Étape 1 : Initialiser la matrice remplie de murs (id du mur)
    id_mur = config_obstacles["mur"]["id"]
    id_vide = config_obstacles["vide"]["id"]
    
    matrice = np.full((hauteur, largeur), id_mur, dtype=int)
    
    # Étape 2 : Algorithme de génération parfait (DFS modifié)
    visite = np.zeros((hauteur, largeur), dtype=bool)
    
    def creuser(x, y):
        visite[y, x] = True
        matrice[y, x] = id_vide
        
        # Directions : (dx, dy) de 2 cases pour laisser un mur entre chaque cellule
        directions = [(0, 2), (0, -2), (2, 0), (-2, 0)]
        random.shuffle(directions)
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 < nx < largeur - 1 and 0 < ny < hauteur - 1 and not visite[ny, nx]:
                # On creuse la case intermédiaire et la case cible
                matrice[y + dy//2, x + dx//2] = id_vide
                creuser(nx, ny)

    # Lancer la génération depuis le coin supérieur gauche
    creuser(1, 1)
    
    # Étape 3 : Placer le Départ et l'Arrivée
    matrice[1, 1] = config_obstacles["depart"]["id"]
    matrice[hauteur - 2, largeur - 2] = config_obstacles["arrivee"]["id"]
    
    # Étape 4 : Injecter les obstacles franchissables (Ex: Boue, Pièges)
    # On cherche toutes les cases vides (hors départ et arrivée)
    cases_vides = np.argwhere(matrice == id_vide)
    
    # Récupérer la liste des obstacles franchissables (danger > 0)
    obstacles_franchissables = [
        obs for name, obs in config_obstacles.items() if obs["danger"] > 0
    ]
    
    if obstacles_franchissables:
        for y, x in cases_vides:
            # 15% de chance de transformer une case vide en obstacle
            if random.random() < 0.15:
                obs_choisi = random.choice(obstacles_franchissables)
                matrice[y, x] = obs_choisi["id"]
                
    return matrice

# ==========================================
# 3. CONVERSION GRAPHIQUE VIA OPENCV
# ==========================================
def afficher_labyrinthe_opencv(matrice, config_obstacles, taille_pixel=20):
    """
    Convertit la matrice numérique en image de pixels colorés et l'affiche.
    """
    hauteur, largeur = matrice.shape
    # Créer une image de destination en 3 canaux (BGR pour OpenCV)
    img = np.zeros((hauteur * taille_pixel, largeur * taille_pixel, 3), dtype=np.uint8)
    
    # Créer une table de correspondance inversée [id] -> Couleur
    table_couleurs = {obs["id"]: obs["couleur"] for obs in config_obstacles.values()}
    
    # Remplir l'image pixel par pixel (redimensionné)
    for y in range(hauteur):
        for x in range(largeur):
            id_cellule = matrice[y, x]
            couleur = table_couleurs.get(id_cellule, (255, 255, 255))
            
            # Dessiner un rectangle pour simuler un gros pixel
            cv2.rectangle(
                img, 
                (x * taille_pixel, y * taille_pixel), 
                ((x + 1) * taille_pixel, (y + 1) * taille_pixel), 
                couleur, 
                -1
            )
            
    # Affichage de la fenêtre OpenCV
    cv2.imshow("Generateur de Labyrinthe", img)
    print("Appuyez sur n'IMPORTE QUELLE TOUCHE dans la fenêtre graphique pour fermer.")
    cv2.waitKey(0)
    cv2.destroyAllWindows()

# ==========================================
# 4. EXÉCUTION DU PROGRAMME
# ==========================================
if __name__ == "__main__":
    # Les dimensions doivent être impaires pour l'algorithme de génération
    LARGEUR = 31
    HAUTEUR = 21
    TAILLE_CASE_PIXELS = 25
    
    print("Génération de la matrice...")
    labyrinthe_matrice = generer_labyrinthe(LARGEUR, HAUTEUR, OBSTACLES_CONFIG)
    
    print("\nMatrice générée (Aperçu numérique) :")
    print(labyrinthe_matrice)
    
    print("\nOuverture de la fenêtre graphique...")
    afficher_labyrinthe_opencv(labyrinthe_matrice, OBSTACLES_CONFIG, TAILLE_CASE_PIXELS)
