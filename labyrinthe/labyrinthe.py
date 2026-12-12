# deplacement
import random, cv2
import numpy as np

# Définition des obstacles
obstacles_definition = {
    "vide": {"id": 0, "danger": 0, "couleur": (255, 255, 255)},        # Blanc
    "mur": {"id": 1, "danger": -1, "couleur": (0, 0, 0)},              # Noir
    "depart": {"id": 2, "danger": 0, "couleur": (0, 255, 0)},          # Vert
    "arrivee": {"id": 3, "danger": 0, "couleur": (0, 0, 255)},         # Rouge
    "boue": {"id": 4, "danger": 5, "couleur": (42, 100, 180)},         # Marron (Pénalité: 5)
    "piège": {"id": 5, "danger": 20, "couleur": (0, 165, 255)},        # Orange (Pénalité: 20)
}

# Couleur du carrée pour le joueur (Cyan/Bleu clair)
COULEUR_JOUEUR = (255, 255, 0) 

def labyrinthe_creation(largeur, hauteur, obstacles):
    """Génère une matrice avec de faux chemins et 2 à 3 chemins alternatifs."""
    id_mur = obstacles["mur"]["id"]
    id_vide = obstacles["vide"]["id"]

    matrice = np.full((hauteur, largeur), id_mur, dtype=int)
    visite = np.zeros((hauteur, largeur), dtype=bool)
    
    def creuser(x, y):
        visite[y, x] = True
        matrice[y, x] = id_vide
        directions = [(0, 2), (0, -2), (2, 0), (-2, 0)]
        random.shuffle(directions)
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if 0 < nx < largeur - 1 and 0 < ny < hauteur - 1 and not visite[ny, nx]:
                matrice[y + dy//2, x + dx//2] = id_vide
                creuser(nx, ny)
    
    # Génération du labyrinthe de base
    creuser(1, 1)
    
    # Étape 2 : Créer volontairement 2 à 3 chemins alternatifs (boucles)
    murs_interieurs = []
    for y in range(2, hauteur - 2):
        for x in range(2, largeur - 2):
            if matrice[y, x] == id_mur:
                if (matrice[y, x-1] == id_vide and matrice[y, x+1] == id_vide) or \
                   (matrice[y-1, x] == id_vide and matrice[y+1, x] == id_vide):
                    murs_interieurs.append((x, y))
                    
    nb_murs_a_casser = min(random.randint(3, 5), len(murs_interieurs))
    murs_choisis = random.sample(murs_interieurs, nb_murs_a_casser)
    for x, y in murs_choisis:
        matrice[y, x] = id_vide

    # Placer les cases de départ et d'arrivée
    matrice[1, 1] = obstacles["depart"]["id"]
    matrice[hauteur - 2, largeur - 2] = obstacles["arrivee"]["id"]
    
    # Injecter les obstacles (Boue, Pièges)
    cases_vides = np.argwhere(matrice == id_vide)
    obstacles_franchissables = [obs for name, obs in obstacles.items() if obs["danger"] > 0]
    
    if obstacles_franchissables:
        for y, x in cases_vides:
            if random.random() < 0.20: # 20% de chance d'obstacle
                obs_choisi = random.choice(obstacles_franchissables)
                matrice[y, x] = obs_choisi["id"]
                
    return matrice


def generer_image_labyrinthe(matrice, px_j, py_j, pixel_size):
    """Dessine le labyrinthe et le joueur."""
    hauteur, largeur = matrice.shape
    img = np.zeros((hauteur * pixel_size, largeur * pixel_size, 3), dtype=np.uint8)
    table_couleurs = {obs["id"]: obs["couleur"] for obs in obstacles_definition.values()}
    
    for y in range(hauteur):
        for x in range(largeur):
            id_cellule = matrice[y, x]
            couleur = table_couleurs.get(id_cellule, (255, 255, 255))
            
            cv2.rectangle(
                img, 
                (x * pixel_size, y * pixel_size), 
                ((x + 1) * pixel_size, (y + 1) * pixel_size), 
                couleur, 
                -1
            )
            
    # dessiner le joueur par-dessus la case actuelle
    cv2.rectangle(
        img,
        (px_j * pixel_size + 2, py_j * pixel_size + 2),
        ((px_j + 1) * pixel_size - 2, (py_j + 1) * pixel_size - 2),
        COULEUR_JOUEUR,
        -1
    )
    return img


def lancer_jeu(matrice, pixel_size=20):
    """code gérant les entrées clavier et les déplacements."""
    hauteur, largeur = matrice.shape
    
    # Position initiale du joueur ( 1,1)
    px, py = 1, 1
    penalite_totale = 0
    
    # Dictionnaire inversé pour lier l'ID à la pénalité de danger
    danger_map = {obs["id"]: obs["danger"] for obs in obstacles_definition.values()}
    id_mur = obstacles_definition["mur"]["id"]
    id_arrivee = obstacles_definition["arrivee"]["id"]

    print("\n starting")
    print("Contrôles : FLÈCHES ou Z,Q,S,D. Échap pour quitter.")
    print(f"Pénalité actuelle : {penalite_totale}")

    # Créer la fenêtre OpenCV
    cv2.namedWindow("Labyrinthe - Jeu interactif")

    while True:
        frame = generer_image_labyrinthe(matrice, px, py, pixel_size)
        cv2.imshow("Labyrinthe - Jeu interactif", frame)
        
        # Attendre une touche pendant 100ms
        key = cv2.waitKey(100) & 0xFF
        
        # Fermerture avec la touche Échap (27)
        if key == 27:
            print("Partie abandonnée.")
            break
            
        # Variables de déplacement temporaires
        dx, dy = 0, 0
        
        # Flèche Haut ou 'z'
        if key == 82 or key == ord('z') or key == ord('Z'):
            dx, dy = 0, -1
        # Flèche Bas ou 's'
        elif key == 84 or key == ord('s') or key == ord('S'):
            dx, dy = 0, 1
        # Flèche Gauche ou 'q'
        elif key == 81 or key == ord('q') or key == ord('Q'):
            dx, dy = -1, 0
        # Flèche Droite ou 'd'
        elif key == 83 or key == ord('d') or key == ord('D'):
            dx, dy = 1, 0

        # mouvement est demandé
        if dx != 0 or dy != 0:
            nx, ny = px + dx, py + dy
            
            # Vérifie les limites de la grille et s'assurer que ce n'est pas un mur
            if 0 <= nx < largeur and 0 <= ny < hauteur:
                if matrice[ny, nx] != id_mur:
                    # Si le déplacement est valide, on met à jour la position
                    px, py = nx, ny
                    
                    # Appliquer et cumuler la pénalité de la case si possible
                    degat = danger_map.get(matrice[py, px], 0)
                    if degat > 0:
                        penalite_totale += degat
                        print(f"💥 Obstacle touché ! +{degat} points (Total pénalité : {penalite_totale})")
                        # Optionnel : On nettoie la case après passage pour ne pas écoper deux fois du piège
                        matrice[py, px] = obstacles_definition["vide"]["id"]

                    # vérifier si le joueur a atteint l'arrivée
                    if matrice[py, px] == id_arrivee:
                        # Un dernier rendu pour voir le joueur sur la case d'arrivée
                        frame = generer_image_labyrinthe(matrice, px, py, pixel_size)
                        cv2.imshow("Labyrinthe - Jeu interactif", frame)
                        cv2.waitKey(500)
                        
                        print("\n! sortie trouvée !")
                        print(f"Total des pénalités: {penalite_totale} (minimiser autant que possible ce nombre)")
                        break

    cv2.destroyAllWindows()
    
    #sauvegarde de la carte finale du labyrinthe o/n y/n
    sauvegarder = input("\n enregistrer la carte finale du labyrinthe en image ? (o/n) : ").strip().lower()
    if sauvegarder == 'o':
        nom_fichier = input("Entrez le nom du fichier (exemple.png) : ").strip()
        if not nom_fichier.endswith(('.png', '.jpg', '.jpeg')):
            nom_fichier += ".png"
        #sauvegarder le rendu neutre (sans le joueur pour avoir la carte propre)
        carte_propre = generer_image_labyrinthe(matrice, -1, -1, pixel_size)
        cv2.imwrite(nom_fichier, carte_propre)
        print(f"Votre image {nom_fichier} a été sauvegardée avec succès!")


if __name__ == "__main__":
    largeur = 71 
    hauteur = 51
    pixel_size = 20 
    
    labyrinthe_matrice = labyrinthe_creation(largeur, hauteur, obstacles=obstacles_definition)
    lancer_jeu(labyrinthe_matrice, pixel_size)
