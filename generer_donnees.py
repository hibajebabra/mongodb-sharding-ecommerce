"""Génère trois collections JSON fictives et cohérentes pour MongoDB.
Exécution : python generer_donnees.py (aucune dépendance externe).
"""
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

NB_CLIENTS = 1000
NB_PRODUITS = 500
NB_COMMANDES = 10000
SEED = 42
rng = random.Random(SEED)
DOSSIER = Path(__file__).resolve().parent / 'data'

PRENOMS = ['Ahmed', 'Youssef', 'Omar', 'Mehdi', 'Hamza', 'Amine', 'Anas', 'Ilyas', 'Karim', 'Rachid', 'Salma', 'Imane', 'Sara', 'Nadia', 'Khadija', 'Fatima', 'Aya', 'Meryem', 'Hajar', 'Lina']
NOMS = ['Amrani', 'Alaoui', 'Bennani', 'Idrissi', 'Berrada', 'Tazi', 'Chraibi', 'El Fassi', 'Benjelloun', 'Naciri', 'Lahlou', 'Mansouri', 'Raji', 'Saidi', 'Haddad', 'Bouzid', 'El Mansouri', 'Rami', 'Karimi', 'Ziani']
VILLES = ['Casablanca', 'Rabat', 'Fès', 'Marrakech', 'Tanger', 'Agadir', 'Meknès', 'Oujda', 'Kénitra', 'Tétouan']
# Chaque article a une fourchette de prix en MAD. Dix catégories x dix articles x cinq marques fictives.
CATALOGUE = {
    'Informatique': [('Ordinateur portable',3500,12000),('Clavier',80,600),('Souris',50,350),('Écran',800,3500),('SSD',250,1200),('Webcam',120,650),('Routeur',200,900),('Imprimante',600,2400),('Clé USB',45,220),('Hub USB',80,450)],
    'Téléphonie': [('Smartphone',900,9000),('Chargeur',50,250),('Coque',30,180),('Écouteurs',60,800),('Batterie externe',120,450),('Support téléphone',40,180),('Câble USB-C',30,150),('Verre trempé',25,100),('Montre connectée',250,1800),('Enceinte Bluetooth',150,900)],
    'Maison': [('Lampe',90,500),('Coussin',45,190),('Tapis',150,900),('Rideau',120,600),('Horloge',60,350),('Étagère',200,950),('Panier',45,250),('Miroir',100,600),('Couverture',120,500),('Vase',45,300)],
    'Cuisine': [('Poêle',100,450),('Casserole',90,500),('Bouilloire',150,450),('Mixeur',250,950),('Assiettes',90,350),('Verres',50,220),('Planche à découper',40,170),('Balance cuisine',80,250),('Moulin à café',120,600),('Boîte repas',40,160)],
    'Mode': [('T-shirt',70,250),('Jean',180,550),('Veste',250,900),('Chemise',120,450),('Baskets',200,850),('Sac à dos',120,450),('Ceinture',50,220),('Pull',130,450),('Casquette',50,180),('Écharpe',60,250)],
    'Sport': [('Tapis de yoga',100,350),('Haltères',100,600),('Ballon',75,300),('Corde à sauter',35,150),('Gourde',40,180),('Sac de sport',120,450),('Raquette',120,700),('Gants de sport',70,250),('Élastiques fitness',50,220),('Casque vélo',180,650)],
    'Beauté': [('Shampooing',35,160),('Savon',15,70),('Crème visage',60,280),('Brosse cheveux',30,180),('Gel douche',25,130),('Baume lèvres',25,100),('Lotion corps',45,200),('Trousse toilette',40,180),('Miroir de poche',25,100),('Peigne',15,70)],
    'Jardin': [('Pot de fleurs',30,180),('Arrosoir',40,200),('Sécateur',60,280),('Gants jardin',30,130),('Pelle jardin',40,200),('Tuyau arrosage',100,450),('Terreau',30,140),('Pulvérisateur',50,250),('Graines aromatiques',15,70),('Jardinière',70,320)],
    'Papeterie': [('Cahier',15,65),('Stylo',10,75),('Carnet',25,120),('Classeur',20,90),('Trousse',25,110),('Calculatrice',60,400),('Agenda',40,180),('Bloc-notes',15,65),('Feutres',30,150),('Règle',10,45)],
    'Loisirs': [('Puzzle',50,240),('Jeu de société',90,450),('Livre',40,200),('Kit peinture',70,350),('Kit dessin',60,280),('Jeu de cartes',25,120),('Maquette',80,400),('Album photo',50,250),('Kit origami',30,140),('Pelote laine',25,100)]
}
MARQUES = ['Novalya', 'Rivento', 'Lumera', 'Solvani', 'Tazora']


def date_json(dt):
    # MongoDB Extended JSON : import comme date BSON et non simple chaîne.
    return {'$date': dt.isoformat(timespec='seconds').replace('+00:00', 'Z')}


def date_aleatoire(debut, fin):
    return debut + timedelta(seconds=rng.randrange(int((fin - debut).total_seconds()) + 1))


def enregistrer(nom, documents):
    chemin = DOSSIER / f'{nom}.json'
    with chemin.open('w', encoding='utf-8') as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(f'{chemin.name}: {len(documents):,} documents')


def main():
    DOSSIER.mkdir(parents=True, exist_ok=True)
    debut_clients = datetime(2023, 1, 1, tzinfo=timezone.utc)
    fin_clients = datetime(2024, 12, 31, 23, 59, 59, tzinfo=timezone.utc)
    debut_commandes = datetime(2025, 1, 1, tzinfo=timezone.utc)
    fin_commandes = datetime(2026, 11, 30, 23, 59, 59, tzinfo=timezone.utc)
    clients = []
    for i in range(1, NB_CLIENTS + 1):
        clients.append({'_id': i, 'nom': rng.choice(NOMS), 'prenom': rng.choice(PRENOMS),
                        'email': f'client{i:04d}@example.com', 'ville': rng.choice(VILLES),
                        'date_inscription': date_json(date_aleatoire(debut_clients, fin_clients))})

    produits = []
    for categorie, articles in CATALOGUE.items():
        for article, minimum, maximum in articles:
            for marque in MARQUES:
                produits.append({'_id': len(produits) + 1, 'nom': f'{article} {marque}',
                                 'categorie': categorie, 'prix': rng.randint(minimum, maximum),
                                 'stock': rng.randint(0, 300)})
    assert NB_PRODUITS == len(produits), 'Adapter le catalogue si NB_PRODUITS change.'
    assert NB_COMMANDES >= NB_CLIENTS > 0
    # Au moins une commande pour chaque client, puis commandes supplémentaires aléatoires.
    ids_clients = list(range(1, NB_CLIENTS + 1))
    ids_clients += [rng.randint(1, NB_CLIENTS) for _ in range(NB_COMMANDES - NB_CLIENTS)]
    rng.shuffle(ids_clients)
    commandes = []
    for i, client_id in enumerate(ids_clients, 1):
        lignes = []
        for produit in rng.sample(produits, rng.choices([1,2,3,4,5], weights=[40,30,18,9,3])[0]):
            quantite = rng.choices([1,2,3], weights=[75,20,5])[0]
            lignes.append({'produit_id': produit['_id'], 'quantite': quantite, 'prix_unitaire': produit['prix']})
        montant = sum(l['quantite'] * l['prix_unitaire'] for l in lignes)
        commandes.append({'_id': i, 'client_id': client_id,
                          'date': date_json(date_aleatoire(debut_commandes, fin_commandes)),
                          'montant': montant, 'produits': lignes,
                          'statut': rng.choices(['livree','en_preparation','expediee','annulee'], weights=[80,7,8,5])[0]})

    # Validation avant export : volumes, unicité, références et montants.
    ids_c = {c['_id'] for c in clients}
    prix = {p['_id']: p['prix'] for p in produits}
    assert len(ids_c) == len(clients) == NB_CLIENTS
    assert len(prix) == len(produits) == NB_PRODUITS
    assert len({c['_id'] for c in commandes}) == len(commandes) == NB_COMMANDES
    assert {c['client_id'] for c in commandes} == ids_c
    for c in commandes:
        assert 1 <= len(c['produits']) <= 5
        assert len({l['produit_id'] for l in c['produits']}) == len(c['produits'])
        assert all(l['produit_id'] in prix and l['prix_unitaire'] == prix[l['produit_id']] and l['quantite'] > 0 for l in c['produits'])
        assert c['montant'] == sum(l['quantite'] * l['prix_unitaire'] for l in c['produits'])
    for nom, docs in [('clients', clients), ('produits', produits), ('commandes', commandes)]:
        enregistrer(nom, docs)
    print('Validation réussie : identifiants, références et montants cohérents.')
    print(f'Total : {len(clients) + len(produits) + len(commandes):,} documents.')


if __name__ == '__main__':
    main()
