#!/usr/bin/env python3
"""
Simulateur de données d’entreprise (clients, produits, employés, ventes).

Aucune dépendance : bibliothèque standard Python 3.8+.

Exemples :
  python simulateur_entreprise.py                                  # démo par défaut
  python simulateur_entreprise.py --pays CI --secteur agro --ca 250000000 --masse-salariale 12000000
  python simulateur_entreprise.py --reel-clients mes_clients.csv --reel-produits mes_produits.csv
  python simulateur_entreprise.py --profil profil.json --formats csv json sqlite
  python simulateur_entreprise.py --exemple-profil                 # crée un profil.json à adapter

Fichiers « réels » (CSV, séparateur « ; », avec en-tête) :
  clients  : nom;ville;type            (type = B2B ou B2C, facultatif)
  produits : nom;prix;categorie        (categorie facultative)
  employes : nom;departement;poste;salaire
"""
import argparse, bisect, csv, json, math, os, random, sqlite3, unicodedata
from datetime import date, timedelta
from datas import *

# ----------------------------------------------------------------- Référentiels
SECTEURS = {
    "retail":  {"prix": (8, 300),    "cat": {"Maison": "Lampe,Table,Chaise,Tapis,Vase,Miroir",
                                             "Mode": "Sac,Veste,Écharpe,Chaussures,Ceinture,Robe",
                                             "Électronique": "Enceinte,Casque,Chargeur,Montre connectée,Webcam,Clavier"}},
    "saas":    {"prix": (20, 1500),  "cat": {"Abonnements": "Licence Starter,Licence Pro,Licence Équipe,Licence Entreprise",
                                             "Services": "Intégration,Formation,Support premium,Audit",
                                             "Modules": "Module Facturation,Module CRM,Module Analytics,Module API"}},
    "indus":   {"prix": (5, 4000),   "cat": {"Pièces": "Roulement,Vanne,Joint,Engrenage,Capteur,Moteur",
                                             "Équipements": "Pompe,Compresseur,Convoyeur,Presse",
                                             "Consommables": "Lubrifiant,Filtre,Courroie,Gants"}},
    "conseil": {"prix": (150, 6000), "cat": {"Missions": "Audit,Diagnostic,Accompagnement,Étude de marché,Coaching",
                                             "Formations": "Atelier,Séminaire,Formation certifiante",
                                             "Abonnements": "Veille sectorielle,Support mensuel"}},
    "agro":    {"prix": (2, 120),    "cat": {"Produits frais": "Mangue,Ananas,Banane plantain,Tomate,Igname",
                                             "Transformés": "Jus,Confiture,Huile,Farine,Chocolat,Café",
                                             "Emballés": "Lot cadeau,Carton export,Pack découverte"}},
}
ADJ = "Classic,Premium,Eco,Pro,Plus,Max,Lite,Select,Bio".split(",")
NOMS_CI = ("Kouadio,Aya,Yao,Awa,Koffi,Adjoua,Mamadou,Fatou,Ibrahim,Mariam,Serge,Nadège,Jean-Marc,Aminata,Désiré,Christelle,Séraphin,Fanta,Emmanuel,Affoué".split(","),
           "Koné,Traoré,Kouassi,N’Guessan,Diabaté,Bamba,Coulibaly,Ouattara,Yao,Touré,Konan,Soro,Fofana,Kouamé,Sangaré,Diomandé,Gnagne,Aka,Tano,Zadi".split(","))
NOMS=(nomsfamilles.replace('"',"").split("\n"),prenoms.replace('"',"").split("\n"))
Villes=villes_ivoire.replace('"',"")
# print(f"{NOMS} \n\n {Villes}")
Indice_telephonique="+225 07"
domaine="ci"
PAYS = {
    "CI": ( "XOF",656, 0.30,0.75,NOMS,Villes,Indice_telephonique,domaine ),
}
DEPARTEMENTS = [  # nom, salaire mensuel de base (EUR), poids, postes
    ("Direction", 6500, 0.3, "Directeur général,Directeur adjoint"),
    ("Commercial", 3000, 3.0, "Commercial,Responsable ventes,Chargé de clientèle"),
    ("Marketing", 3000, 1.5, "Chargé de marketing,Community manager,Responsable communication"),
    ("Finance", 3400, 1.5, "Comptable,Contrôleur de gestion,Responsable financier"),
    ("RH", 3100, 1.0, "Chargé RH,Responsable recrutement"),
    ("IT", 3800, 2.0, "Développeur,Administrateur système,Data analyst"),
    ("Opérations", 2600, 4.0, "Opérateur,Logisticien,Technicien,Responsable stock"),
    ("Support", 2400, 2.0, "Conseiller client,Agent support"),
]
SAISONS = {
    "none":   [1] * 12,
    "retail": [.8, .7, .8, .9, .9, .9, 1, .8, 1, 1.1, 1.6, 2],
    "b2b":    [.9, 1, 1.1, 1.1, 1, 1.1, .9, .5, 1.2, 1.2, 1.1, 1],
    "agro":   [1, 1, 1, 1.1, 1.3, 1.4, 1.3, 1.2, 1, .9, .9, 1],
}
PREFIXES = "Atlas,Horizon,Nova,Delta,Sahel,Alpha,Orion,Baobab,Lumière,Vertex,Opale,Zenith".split(",")
ACTIVITES = "Logistique,Distribution,Industries,Conseil,Négoce,Services,Technologies,Group,Solutions,Trading".split(",")
FORMES = ["SARL", "SAS", "SA"]

CONFIG_DEFAUT = {
    "entreprise": "Atlas Distribution", "secteur": "retail", "pays": "CI", "graine": 42,
    "employes": random.randint(40,90), "clients": random.randint(150,300), "produits": random.randint(30,120), "part_b2b": 0.4, "mois": 12,
    "commandes_par_client_an": 4.0, "saisonnalite": "none",
    "ca_annuel": None,          # CA annuel cible (devise locale) -> ajuste le nombre de commandes
    "masse_salariale": None,    # masse salariale mensuelle cible -> ajuste les salaires fictifs
    "completer": True,          # compléter les données réelles par des données fictives
    "reel": {"clients": None, "produits": None, "employes": None},
}


# ----------------------------------------------------------------- Utilitaires
def slug(s):
    s = unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower()
    return ".".join(filter(None, "".join(c if c.isalnum() else " " for c in s).split()))


def lire_csv(chemin):
    if not chemin:
        return []
    with open(chemin, newline="", encoding="utf-8-sig") as f:
        return [{(k or "").strip().lower(): (v or "").strip() for k, v in r.items()}
                for r in csv.DictReader(f, delimiter=";")]


def nombre(s, defaut=0.0):
    try:
        return float(str(s).replace(" ", "").replace(",", "."))
    except ValueError:
        return defaut


class Tirage:
    """Tirages pondérés rapides (somme cumulée + dichotomie)."""
    def __init__(self, rnd, poids):
        self.rnd, self.cum, s = rnd, [], 0.0
        for p in poids:
            s += p
            self.cum.append(s)

    def __call__(self):
        return min(bisect.bisect_left(self.cum, self.rnd.random() * self.cum[-1]), len(self.cum) - 1)


# ----------------------------------------------------------------- Simulateur
class Simulateur:
    def __init__(self, cfg):
        self.cfg = {**CONFIG_DEFAUT, **cfg}
        self.cfg["reel"] = {**CONFIG_DEFAUT["reel"], **cfg.get("reel", {})}
        self.rnd = random.Random(self.cfg["graine"])
        self.devise, self.taux, self.idx_sal, self.idx_prix, self.noms, villes, self.tel, self.tld = PAYS[self.cfg["pays"]]
        self.villes = villes.split(",")
        self.aujourdhui = date.today()

    # -- briques
    def personne(self):
        return self.rnd.choice(self.noms[0]), self.rnd.choice(self.noms[1])

    def telephone(self):
        return self.tel + " ".join(f"{self.rnd.randint(0, 99):02d}" for _ in range(4))

    # -- employés
    def employes(self):
        c, r, E = self.cfg, self.rnd, []
        for l in lire_csv(c["reel"]["employes"]):
            prenom, _, nom = l.get("nom", "").partition(" ")
            sal = nombre(l.get("salaire"))
            E.append({"prenom": prenom, "nom": nom, "departement": l.get("departement") or "Opérations",
                      "poste": l.get("poste") or "Collaborateur", "salaire_mensuel": sal, "_reel": sal > 0})
        cible = max(c["employes"], len(E)) if c["completer"] else len(E)
        tir = Tirage(r, [d[2] for d in DEPARTEMENTS])
        while len(E) < cible:
            dep = DEPARTEMENTS[0] if not E else DEPARTEMENTS[tir()]
            p, n = self.personne()
            E.append({"prenom": p, "nom": n, "departement": dep[0], "poste": r.choice(dep[3].split(",")),
                      "salaire_mensuel": 0.0, "_reel": False})
        base = {d[0]: d for d in DEPARTEMENTS}
        premier = {}
        for i, e in enumerate(E):
            premier.setdefault(e["departement"], i)
            e["_anc"] = 12 if i == 0 else int(r.random() * r.random() * 10)
            if not e["_reel"]:
                d = base.get(e["departement"], DEPARTEMENTS[6])
                chef = 1.5 if premier[e["departement"]] == i and i > 0 else 1
                e["salaire_mensuel"] = d[1] * (.8 + r.random() * .6) * (1 + e["_anc"] * .02) * chef * self.idx_sal * self.taux
        cible_m = c["masse_salariale"]
        if cible_m:
            reel = sum(e["salaire_mensuel"] for e in E if e["_reel"])
            fict = sum(e["salaire_mensuel"] for e in E if not e["_reel"])
            if fict > 0 and cible_m > reel:
                f = (cible_m - reel) / fict
                for e in E:
                    if not e["_reel"]:
                        e["salaire_mensuel"] *= f
        arrondi = 5000 if self.taux > 100 else 10
        dom = slug(c["entreprise"]) or "entreprise"
        for i, e in enumerate(E):
            e["id"] = f"E{i + 1:03d}"
            chef = premier[e["departement"]]
            e["manager"] = "" if i == 0 else ("E001" if chef == i else f"E{chef + 1:03d}")
            e["embauche"] = date(self.aujourdhui.year - e.pop("_anc"), r.randint(1, 12), r.randint(1, 28)).isoformat()
            e["salaire_mensuel"] = round(e["salaire_mensuel"] / arrondi) * arrondi
            e["email"] = f"{slug(e['prenom'])}.{slug(e['nom'])}@{dom}.{self.tld}"
            e["ville"] = r.choice(self.villes)
            e.pop("_reel")
        return E

    # -- clients
    def clients(self):
        c, r, C = self.cfg, self.rnd, []
        for l in lire_csv(c["reel"]["clients"]):
            C.append({"nom": l["nom"], "type": (l.get("type") or "B2B").upper(), "ville": l.get("ville") or r.choice(self.villes)})
        cible = max(c["clients"], len(C)) if c["completer"] else len(C)
        while len(C) < cible:
            if r.random() < c["part_b2b"]:
                C.append({"nom": f"{r.choice(PREFIXES)} {r.choice(ACTIVITES)} {r.choice(FORMES)}", "type": "B2B", "ville": r.choice(self.villes)})
            else:
                p, n = self.personne()
                C.append({"nom": f"{p} {n}", "type": "B2C", "ville": r.choice(self.villes)})
        for i, k in enumerate(C):
            k["id"] = f"C{i + 1:04d}"
            if k["type"] == "B2B":
                k["email"] = f"contact@{slug(' '.join(k['nom'].split()[:2]))}.{self.tld}"
            else:
                k["email"] = f"{slug(k['nom'])}@{r.choice(['gmail.com', 'yahoo.fr', 'outlook.com'])}"
            k["telephone"] = self.telephone()
            k["date_creation"] = (self.aujourdhui - timedelta(days=r.randint(30, 1500))).isoformat()
        return C

    # -- produits
    def produits(self):
        c, r, P = self.cfg, self.rnd, []
        sect = SECTEURS[c["secteur"]]
        for l in lire_csv(c["reel"]["produits"]):
            P.append({"nom": l["nom"], "categorie": l.get("categorie") or "Divers", "prix_unitaire": nombre(l.get("prix"))})
        cible = max(c["produits"], len(P)) if c["completer"] else len(P)
        cats, vus, essais = list(sect["cat"]), {p["nom"] for p in P}, 0
        lo, hi = sect["prix"]
        while len(P) < cible and essais < 10000:
            essais += 1
            cat = cats[len(P) % len(cats)]
            nom = f"{r.choice(sect['cat'][cat].split(','))} {r.choice(ADJ)}"
            if nom in vus:
                continue
            vus.add(nom)
            v = lo * (hi / lo) ** (r.random() ** 1.6) * self.idx_prix * self.taux
            v = max(50, round(v / 50) * 50) if self.taux > 100 else (math.floor(v) + .9 if v >= 20 else round(v, 1))
            P.append({"nom": nom, "categorie": cat, "prix_unitaire": v})
        for i, p in enumerate(P):
            p["id"] = f"P{i + 1:03d}"
            p["sku"] = f"{p['categorie'][:3].upper()}-{1000 + i}"
            p["cout_unitaire"] = round(p["prix_unitaire"] * (.4 + r.random() * .35), 2)
            p["stock"] = r.randint(0, 500)
        return P

    # -- ventes
    def ventes(self, E, C, P):
        c, r = self.cfg, self.rnd
        reps = [e for e in E if e["departement"] == "Commercial"] or E
        poids_c = [(1 / (i + 1)) ** .7 for i in range(len(C))]  # loi de Pareto
        r.shuffle(poids_c); tir_c = Tirage(r, poids_c)
        poids_p = [(1 / (i + 1)) ** .6 for i in range(len(P))]; r.shuffle(poids_p); tir_p = Tirage(r, poids_p)
        mois = []
        for m in range(c["mois"] - 1, -1, -1):
            a, mo = divmod(self.aujourdhui.year * 12 + self.aujourdhui.month - 1 - m, 12)
            debut = date(a, mo + 1, 1)
            nj = self.aujourdhui.day if m == 0 else (date(a + (mo == 11), (mo + 1) % 12 + 1, 1) - debut).days
            mois.append((debut, nj, SAISONS[c["saisonnalite"]][mo] * nj / 30))
        tir_m = Tirage(r, [x[2] for x in mois])
        objectif = (c["ca_annuel"] or 0) * c["mois"] / 12
        n_cmd = round(c["clients"] * c["commandes_par_client_an"] * c["mois"] / 12)
        V, total, k = [], 0.0, 0
        while (total < objectif and k < 30000) if objectif else k < n_cmd:
            k += 1
            cli, (debut, nj, _) = C[tir_c()], mois[tir_m()]
            jour = debut + timedelta(days=r.randint(0, nj - 1))
            b2b = cli["type"] == "B2B"
            rem = r.choice([0, 0, 5, 10, 15] if b2b else [0, 0, 0, 10])
            if r.random() < .04: statut = "Annulée"
            elif r.random() < .02: statut = "Remboursée"
            elif (self.aujourdhui - jour).days < 15 and r.random() < .5: statut = "En cours"
            else: statut = "Livrée"
            rep = r.choice(reps)
            for _ in range(1 + (r.random() < .3) + (r.random() < .1)):
                p = P[tir_p()]
                q = r.randint(1, math.ceil(r.random() * r.random() * 20) or 1) if b2b else r.randint(1, 3)
                t = round(q * p["prix_unitaire"] * (1 - rem / 100), 2)
                V.append({"date": jour.isoformat(), "client_id": cli["id"], "client": cli["nom"], "produit_id": p["id"],
                          "produit": p["nom"], "quantite": q, "prix_unitaire": p["prix_unitaire"], "remise_pct": rem,
                          "total": t, "statut": statut, "commercial": f"{rep['prenom']} {rep['nom']}"})
                if statut in ("Livrée", "En cours"):
                    total += t
        V.sort(key=lambda v: v["date"])
        num, cle = 0, None
        for v in V:
            if (v["date"], v["client_id"]) != cle:
                num, cle = num + 1, (v["date"], v["client_id"])
            v["commande"] = f"CMD-{num:05d}"
        return V

    # -- orchestration
    def generer(self):
        E, C, P = self.employes(), self.clients(), self.produits()
        V = self.ventes(E, C, P)
        ok = [v for v in V if v["statut"] in ("Livrée", "En cours")]
        dep = {}
        for v in ok:
            dep[v["client_id"]] = dep.get(v["client_id"], 0) + v["total"]
        classes = sorted(dep.values(), reverse=True)
        for k in C:
            s = dep.get(k["id"], 0)
            k["ca_total"] = round(s)
            n = len(C)
            k["segment"] = ("Inactif" if s == 0 else "Or" if s >= classes[min(n // 10, len(classes) - 1)]
                            else "Argent" if s >= classes[min(int(n * .4), len(classes) - 1)] else "Bronze")
        self.data = {"employes": E, "clients": C, "produits": P, "ventes": V}
        return self.data

    def kpis(self):
        D = self.data
        ok = [v for v in D["ventes"] if v["statut"] in ("Livrée", "En cours")]
        ca = sum(v["total"] for v in ok)
        cmd = len({v["commande"] for v in ok}) or 1
        cout = {p["id"]: p["cout_unitaire"] for p in D["produits"]}
        marge = 1 - sum(v["quantite"] * cout[v["produit_id"]] for v in ok) / (ca or 1)
        top = sorted((k["ca_total"] for k in D["clients"]), reverse=True)
        return {"devise": self.devise, "chiffre_affaires": round(ca), "commandes": cmd,
                "panier_moyen": round(ca / cmd), "masse_salariale_mensuelle": round(sum(e["salaire_mensuel"] for e in D["employes"])),
                "part_ca_top10pct_clients": round(sum(top[:max(1, len(top) // 10)]) / (ca or 1), 3),
                "marge_brute_estimee": round(marge, 3)}


# ----------------------------------------------------------------- Exports
def exporter(data, kpis, dossier, formats):
    os.makedirs(dossier, exist_ok=True)
    if "csv" in formats:
        for nom, lignes in data.items():
            with open(os.path.join(dossier, f"{nom}.csv"), "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=list(lignes[0]), delimiter=";")
                w.writeheader(); w.writerows(lignes)
    if "json" in formats:
        with open(os.path.join(dossier, "donnees.json"), "w", encoding="utf-8") as f:
            json.dump({"kpis": kpis, **data}, f, ensure_ascii=False, indent=1)
    if "sqlite" in formats:
        chemin = os.path.join(dossier, "entreprise.sqlite")
        if os.path.exists(chemin):
            os.remove(chemin)
        con = sqlite3.connect(chemin)
        for nom, lignes in data.items():
            cols = list(lignes[0])
            con.execute(f"CREATE TABLE {nom} ({', '.join(f'{c} ' + ('REAL' if isinstance(lignes[0][c], (int, float)) else 'TEXT') for c in cols)})")
            con.executemany(f"INSERT INTO {nom} VALUES ({','.join('?' * len(cols))})", [[l[c] for c in cols] for l in lignes])
        con.commit(); con.close()


# ----------------------------------------------------------------- CLI
def main():
    ap = argparse.ArgumentParser(description="Simulateur de données d’entreprise", formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--profil", help="fichier JSON de configuration (les options CLI ont priorité)")
    ap.add_argument("--exemple-profil", action="store_true", help="écrit profil.json et quitte")
    ap.add_argument("--entreprise"); ap.add_argument("--secteur", choices=SECTEURS); ap.add_argument("--pays", choices=PAYS)
    ap.add_argument("--graine", type=int); ap.add_argument("--employes", type=int); ap.add_argument("--clients", type=int)
    ap.add_argument("--produits", type=int); ap.add_argument("--mois", type=int)
    ap.add_argument("--part-b2b", type=float, help="0 à 1"); ap.add_argument("--saisonnalite", choices=SAISONS)
    ap.add_argument("--ca", type=float, help="CA annuel cible (devise locale)")
    ap.add_argument("--masse-salariale", type=float, help="masse salariale mensuelle cible")
    ap.add_argument("--reel-clients"); ap.add_argument("--reel-produits"); ap.add_argument("--reel-employes")
    ap.add_argument("--sans-completion", action="store_true", help="n’utiliser que les données réelles fournies")
    ap.add_argument("--sortie", default="sortie"); ap.add_argument("--formats", nargs="+", default=["csv", "json"], choices=["csv", "json", "sqlite"])
    a = ap.parse_args()

    if a.exemple_profil:
        with open("profil.json", "w", encoding="utf-8") as f:
            json.dump(CONFIG_DEFAUT, f, ensure_ascii=False, indent=2)
        return print("profil.json créé : adaptez-le puis lancez --profil profil.json")

    cfg = {}
    if a.profil:
        with open(a.profil, encoding="utf-8") as f:
            cfg = json.load(f)
    for cle, val in {"entreprise": a.entreprise, "secteur": a.secteur, "pays": a.pays, "graine": a.graine, "employes": a.employes,
                     "clients": a.clients, "produits": a.produits, "mois": a.mois, "part_b2b": a.part_b2b,
                     "saisonnalite": a.saisonnalite, "ca_annuel": a.ca, "masse_salariale": a.masse_salariale}.items():
        if val is not None:
            cfg[cle] = val
    if a.sans_completion:
        cfg["completer"] = False
    reel = cfg.setdefault("reel", {})
    for cle, val in {"clients": a.reel_clients, "produits": a.reel_produits, "employes": a.reel_employes}.items():
        if val:
            reel[cle] = val

    sim = Simulateur(cfg)
    data = sim.generer()
    k = sim.kpis()
    exporter(data, k, a.sortie, a.formats)
    print(f"✔ {sim.cfg['entreprise']} — {len(data['employes'])} employés, {len(data['clients'])} clients, "
          f"{len(data['produits'])} produits, {len(data['ventes'])} lignes de vente → ./{a.sortie}/")
    for nom, val in k.items():
        print(f"  {nom:<30} {val:,}".replace(",", " ") if isinstance(val, (int, float)) else f"  {nom:<30} {val}")


if __name__ == "__main__":
    main()
