# import random,cv2
# import numpy as np

# # definition des obstacles(à completer ou modifier)
# obstacles_definition = {
#     "vide": {"id": 0, "danger": 0, "couleur": (255, 255, 255)},        # Blanc
#     "mur": {"id": 1, "danger": -1, "couleur": (0, 0, 0)},              # Noir
#     "depart": {"id": 2, "danger": 0, "couleur": (0, 255, 0)},          # Vert
#     "arrivee": {"id": 3, "danger": 0, "couleur": (0, 0, 255)},         # Rouge
#     "boue": {"id": 4, "danger": 5, "couleur": (42, 100, 180)},         # Marron (Pénalité: 5)
#     "piège": {"id": 5, "danger": 20, "couleur": (0, 165, 255)},        # Orange (Pénalité: 20)
# }

# def labyrinthe_creation(largeur, hauteur, obstacles):
#     """genère une matrice de base pour le labyrinthe avec 
#     des murs et des chemins, puis ajoute les elements du 
#     ditionaire obstacle_definition"""

#     # étape 1: Initialiser la matrice remplie de murs (id du mur)
#     id_mur = obstacles["mur"]["id"]
#     id_vide = obstacles["vide"]["id"]

#     matrice = np.full((hauteur, largeur), id_mur, dtype=int)
    
#     # étape 2 : Algorithme de génération (DFS modifié)
#     visite = np.zeros((hauteur, largeur), dtype=bool)
    
#     def creuser(x, y,deepht=None):
#         visite[y, x] = True
#         matrice[y, x] = id_vide
#         # Directions : (dx, dy) de 2 cases pour laisser un mur entre chaque cellule
#         directions = [(0, 2), (0, -2), (2, 0), (-2, 0)]
#         random.shuffle(directions)
        
#         for dx, dy in directions:
#             nx, ny = x + dx, y + dy
#             if 0 < nx < largeur - 1 and 0 < ny < hauteur - 1 and not visite[ny, nx]:
#                 # On creuse la case intermédiaire et la case cible
#                 matrice[y + dy//2, x + dx//2] = id_vide
#                 creuser(nx, ny)
    
#     # On commence à la première case en haut à gauche
#     creuser(1,1)
#     creuser(largeur-largeur//2,1) #alternative
    
#     # étape 3 : placer les cases de départ et d'arrivée
#     matrice[1, 1] = obstacles["depart"]["id"]
#     matrice[hauteur - 2, largeur - 2] = obstacles["arrivee"]["id"]
    
#     # étape 4 : injecter les obstacles franchissables (Ex: Boue, Pièges)
#     # on cherche toutes les cases vides (hors départ et arrivée)
#     cases_vides = np.argwhere(matrice == id_vide)
    
#     # Récupérer la liste des obstacles franchissables (danger > 0)
#     obstacles_franchissables = [
#         obs for name, obs in obstacles.items() if obs["danger"] > 0
#     ]
    
#     if obstacles_franchissables:
#         for y, x in cases_vides:
#             # 15% de chance de transformer une case vide en obstacle
#             if random.random() < 0.15:
#                 obs_choisi = random.choice(obstacles_franchissables)
#                 matrice[y, x] = obs_choisi["id"]
                
#     return matrice

# # Rendu graphique via opencv
# def show_labyrinthe(matrice, obstacles, pixel_size=20):
#     """
#     Convertit la matrice numérique en image de pixels colorés et l'affiche.
#     """
#     hauteur, largeur = matrice.shape
#     # Créer une image de destination en 3 canaux (BGR pour OpenCV)
#     img = np.zeros((hauteur * pixel_size, largeur * pixel_size, 3), dtype=np.uint8)
    
#     # Créer une table de correspondance inversée [id] -> Couleur
#     table_couleurs = {obs["id"]: obs["couleur"] for obs in obstacles_definition.values()}
    
#     # Remplir l'image pixel par pixel (redimensionné)
#     for y in range(hauteur):
#         for x in range(largeur):
#             id_cellule = matrice[y, x]
#             couleur = table_couleurs.get(id_cellule, (255, 255, 255))
            
#             # Dessiner un rectangle pour simuler un gros pixel
#             cv2.rectangle(
#                 img, 
#                 (x * pixel_size, y * pixel_size), 
#                 ((x + 1) * pixel_size, (y + 1) * pixel_size), 
#                 couleur, 
#                 -1
#             )
            
#     # Affichage de la fenêtre OpenCV
#     cv2.imshow("Generateur de Labyrinthe", img)
#     print("Appuyez sur n'IMPORTE QUELLE TOUCHE dans la fenêtre graphique pour fermer.")
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()

# # Execution du programme
# if __name__ == "__main__":
#     # les dimensions doivent être impaires (pour l'algorithme de génération)
#     largeur = 61
#     hauteur = 41
#     pixel_size = 19
    
#     print("géneration de matrice")
#     labyrinthe_matrice = labyrinthe_creation(largeur, hauteur, obstacles_definition)
    
#     print("\n matrice générée en sortie ->:")
#     print(labyrinthe_matrice)
    
#     print("\n ouverture de la fenêtre graphique...")
#     show_labyrinthe(labyrinthe_matrice, obstacles_definition, pixel_size)






###########################################
# import random, cv2
# import numpy as np

# # Définition des obstacles
# obstacles_definition = {
#     "vide": {"id": 0, "danger": 0, "couleur": (255, 255, 255)},        # Blanc
#     "mur": {"id": 1, "danger": -1, "couleur": (0, 0, 0)},              # Noir
#     "depart": {"id": 2, "danger": 0, "couleur": (0, 255, 0)},          # Vert
#     "arrivee": {"id": 3, "danger": 0, "couleur": (0, 0, 255)},         # Rouge
#     "boue": {"id": 4, "danger": 5, "couleur": (42, 100, 180)},         # Marron (Pénalité: 5)
#     "piège": {"id": 5, "danger": 20, "couleur": (0, 165, 255)},        # Orange (Pénalité: 20)
# }

# def labyrinthe_creation(largeur, hauteur, obstacles):
#     """Génère une matrice avec de faux chemins et 2 à 3 chemins alternatifs 
#     menant à la sortie, truffés d'obstacles plus ou moins pénalisants."""

#     id_mur = obstacles["mur"]["id"]
#     id_vide = obstacles["vide"]["id"]

#     matrice = np.full((hauteur, largeur), id_mur, dtype=int)
#     visite = np.zeros((hauteur, largeur), dtype=bool)
    
#     def creuser(x, y):
#         visite[y, x] = True
#         matrice[y, x] = id_vide
#         directions = [(0, 2), (0, -2), (2, 0), (-2, 0)]
#         random.shuffle(directions)
        
#         for dx, dy in directions:
#             nx, ny = x + dx, y + dy
#             if 0 < nx < largeur - 1 and 0 < ny < hauteur - 1 and not visite[ny, nx]:
#                 matrice[y + dy//2, x + dx//2] = id_vide
#                 creuser(nx, ny)
    
#     # Étape 1 : Génération de l'arbre couvrant de base (chemins et impasses)
#     creuser(1, 1)
    
#     # Étape 2 : Créer volontairement 2 à 3 chemins alternatifs (boucles/interconnexions)
#     # On va casser quelques murs au hasard pour connecter des chemins isolés
#     murs_interieurs = []
#     for y in range(2, hauteur - 2):
#         for x in range(2, largeur - 2):
#             if matrice[y, x] == id_mur:
#                 # Si le mur sépare deux cases vides horizontalement ou verticalement
#                 if (matrice[y, x-1] == id_vide and matrice[y, x+1] == id_vide) or \
#                    (matrice[y-1, x] == id_vide and matrice[y+1, x] == id_vide):
#                     murs_interieurs.append((x, y))
                    
#     # On casse entre 3 et 5 murs bien placés pour garantir 2 à 3 routes distinctes vers la sortie
#     nb_murs_a_casser = min(random.randint(3, 5), len(murs_interieurs))
#     murs_choisis = random.sample(murs_interieurs, nb_murs_a_casser)
#     for x, y in murs_choisis:
#         matrice[y, x] = id_vide

#     # Étape 3 : Placer les cases de départ et d'arrivée
#     matrice[1, 1] = obstacles["depart"]["id"]
#     matrice[hauteur - 2, largeur - 2] = obstacles["arrivee"]["id"]
    
#     # Étape 4 : Injecter les obstacles (Boue, Pièges)
#     cases_vides = np.argwhere(matrice == id_vide)
#     obstacles_franchissables = [obs for name, obs in obstacles.items() if obs["danger"] > 0]
    
#     if obstacles_franchissables:
#         for y, x in cases_vides:
#             # 20% de chance de transformer une case en obstacle pour bien différencier les routes
#             if random.random() < 0.20:
#                 obs_choisi = random.choice(obstacles_franchissables)
#                 matrice[y, x] = obs_choisi["id"]
                
#     return matrice


# def show_labyrinthe(matrice, obstacles, pixel_size=20):
#     """
#     Convertit la matrice en image, l'affiche et propose de la sauvegarder.
#     """
#     hauteur, largeur = matrice.shape
#     img = np.zeros((hauteur * pixel_size, largeur * pixel_size, 3), dtype=np.uint8)
    
#     table_couleurs = {obs["id"]: obs["couleur"] for obs in obstacles_definition.values()}
    
#     for y in range(hauteur):
#         for x in range(largeur):
#             id_cellule = matrice[y, x]
#             couleur = table_couleurs.get(id_cellule, (255, 255, 255))
            
#             cv2.rectangle(
#                 img, 
#                 (x * pixel_size, y * pixel_size), 
#                 ((x + 1) * pixel_size, (y + 1) * pixel_size), 
#                 couleur, 
#                 -1
#             )
            
#     # Affichage de la fenêtre OpenCV
#     cv2.imshow("Generateur de Labyrinthe Multi-Chemins", img)
#     print("Appuyez sur n'IMPORTE QUELLE TOUCHE dans la fenêtre graphique pour continuer.")
#     cv2.waitKey(0)
#     cv2.destroyAllWindows()
    
#     # Option de sauvegarde de l'image
#     sauvegarder = input("\nVoulez-vous enregistrer ce labyrinthe en image ? (o/n) : ").strip().lower()
#     if sauvegarder == 'o':
#         nom_fichier = input("Entrez le nom du fichier (ex: labyrinthe.png) : ").strip()
#         if not nom_fichier.endswith(('.png', '.jpg', '.jpeg')):
#             nom_fichier += ".png"
#         cv2.imwrite(nom_fichier, img)
#         print(f"La carte du labyrinthe a été sauvegardée avec succès sous le nom '{nom_fichier}' !")


# if __name__ == "__main__":
#     largeur = 61
#     hauteur = 41
#     pixel_size = 15 # Taille légèrement réduite pour mieux voir l'image globale
    
#     print("Génération de la matrice du labyrinthe...")
#     labyrinthe_matrice = labyrinthe_creation(largeur, hauteur, obstacles_definition)
    
#     print("\nOuverture de la fenêtre graphique...")
#     show_labyrinthe(labyrinthe_matrice, obstacles_definition, pixel_size)

