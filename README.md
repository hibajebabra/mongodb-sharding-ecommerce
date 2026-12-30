# MongoDB shardé pour un système distribué de gestion des commandes e-commerce

Projet NoSQL (Bases de données avancées), année universitaire 2026/2027.

Le projet déploie un cluster MongoDB 8.0 shardé avec Docker Compose, y répartit
10 000 commandes selon une clé hachée, compare le routage des requêtes, puis
étend le cluster de 2 à 3 shards.

## Architecture

```mermaid
flowchart TD
    A[Compass / mongosh] --> M[mongos :27017]
    M <--> C[(config server<br/>configRS)]
    M --> S1[(shard1RS)]
    M --> S2[(shard2RS)]
    M --> S3[(shard3RS<br/>ajouté ensuite)]
```

| Service | Rôle | Port |
|---|---|---|
| `config` | Métadonnées du cluster | 27019 (interne) |
| `shard1`, `shard2`, `shard3` | Stockage des données | 27018 (interne) |
| `mongos` | Routeur, point d'entrée | 27017 (localhost) |

## Données

Données entièrement fictives, prix en MAD. Base `ecommerce` :

| Collection | Documents | Shardée |
|---|---|---|
| `clients` | 1 000 | non |
| `produits` | 500 | non |
| `commandes` | 10 000 | oui, sur `{ client_id: "hashed" }` |

Les lignes de produits sont imbriquées dans chaque commande : une seule lecture,
une écriture atomique et le prix d'achat conservé. La clé `client_id` hachée
disperse les identifiants successifs et cible un seul shard pour la recherche
par client.

## Contenu du dépôt

```
├── docker-compose.yml      cluster : config server, 3 shards, mongos
├── generer_donnees.py      génération des données (Python 3, sans dépendance)
├── data/                   clients.json, produits.json, commandes.json
└── docs/                   guide complet des commandes (PDF)
```

## Installation

Prérequis : Docker Desktop et MongoDB Compass (Python 3 seulement pour régénérer
les données).

### 1. Démarrer le cluster

```bash
docker compose up -d config shard1 shard2
```

### 2. Initialiser les replica sets (une seule fois)

```bash
docker compose exec config mongosh --port 27019 --eval 'rs.initiate({_id: "configRS", configsvr: true, members: [{_id: 0, host: "config:27019"}]})'
docker compose exec shard1 mongosh --port 27018 --eval 'rs.initiate({_id: "shard1RS", members: [{_id: 0, host: "shard1:27018"}]})'
docker compose exec shard2 mongosh --port 27018 --eval 'rs.initiate({_id: "shard2RS", members: [{_id: 0, host: "shard2:27018"}]})'
docker compose up -d mongos
```

Sous Windows PowerShell, ouvrir plutôt `mongosh` sans `--eval` et y coller la
commande `rs.initiate(...)`, car les guillemets peuvent être mal transmis.

### 3. Configurer le sharding

Dans le shell de Compass connecté à `mongodb://127.0.0.1:27017`, avant l'import :

```js
sh.addShard("shard1RS/shard1:27018")
sh.addShard("shard2RS/shard2:27018")

use ecommerce
db.createCollection("clients")
db.createCollection("produits")
db.createCollection("commandes")
db.commandes.createIndex({ client_id: "hashed" })
sh.shardCollection("ecommerce.commandes", { client_id: "hashed" })
```

### 4. Importer les données

Dans Compass, importer chaque fichier de `data/` dans la collection du même nom,
puis vérifier : `db.commandes.getShardDistribution()`.

L'ajout du troisième shard et la migration avec `moveRange` sont détaillés dans
[le guide](docs/Guide_commandes_MongoDB_Sharding.pdf).

Pour arrêter sans perdre les données : `docker compose stop`.
`docker compose down -v` supprime les volumes, donc la base.

## Résultats

### Distribution

| | Avant (2 shards) | Après ajout de `shard3RS` |
|---|---|---|
| `shard1RS` | 5 161 (51,61 %) | 5 161 |
| `shard2RS` | 4 839 (48,39 %) | 4 839 |
| `shard3RS` | – | 3 466 |
| Total affiché | 10 000 | 13 466 |

Le total de 13 466 ne signifie pas que des commandes ont été ajoutées :
`shard1RS` et `shard2RS` affichent encore leurs effectifs d'avant la migration.
L'écart de 3 466 correspond aux documents copiés vers `shard3RS`, vraisemblablement
des documents orphelins pas encore nettoyés sur les shards d'origine au moment
de la mesure.

### Requêtes (2 shards, `explain("executionStats")`)

| Indicateur | R1 : `{ client_id: 125 }` | R2 : `{ montant: { $gt: 500 } }` |
|---|---|---|
| Shards interrogés | 1 | 2 |
| Plan | `SINGLE_SHARD` | `SHARD_MERGE` |
| Documents examinés | 12 | 10 000 |
| Documents retournés | 12 | 4 744 |
| Clés d'index examinées | 12 | 0 |
| Temps | 1 ms | 4 ms |

R1 utilise la clé de sharding et ne vise qu'un shard. R2 est diffusée à tous les
shards et parcourt toute la collection. Après la migration, R1 reste ciblée
(`shard3RS`). Les deux requêtes n'ayant ni la même sélectivité ni la même
indexation, l'écart de temps ne s'explique pas par le seul sharding.

## Limites

- Chaque replica set n'a qu'un membre : pas de haute disponibilité.
- L'authentification n'est pas activée : configuration réservée à un usage local.
- Le volume (1,98 MiB) illustre le mécanisme, il ne mesure pas un gain de performance.

## Équipe

BOUASRIA Fatima Zahrae, JEBABRA Hiba, KASSOUH Simane, LOUGMI Khaoula

Encadré par Mme EL MORABIT Yassmina.
