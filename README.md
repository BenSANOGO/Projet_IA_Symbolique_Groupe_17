# LandGuard Neuro-Symbolic AI

Système hybride de régulation foncière intelligente combinant Logique de Description, SWI-Prolog, ProbLog et DeepProbLog.

## Prérequis

- Python 3.9+
- SWI-Prolog 9.x
- PyTorch 2.x


pip install torch pandas pyswip deepproblog


**Installation SWI-Prolog :**
- Linux : `sudo apt install swi-prolog`
- Windows : https://www.swi-prolog.org/download/stable
- macOS : `brew install swi-prolog`

## Structure du projet (classée par partie)

LandGuard_AI/
│
├── README.md
│
├── partie1_DL/                          # Partie 1 — Logique de Description (20 pts)
│   ├── knowledge_base.pl                  # TBox DL + 8 contraintes d'intégrité
│   ├── description_logic.md               # 10 axiomes DL formalisés
│   └── diagramme_concepts.dot             # Diagramme des concepts
│
├── partie2_Prolog/                      # Partie 2 — Raisonnement Symbolique (20 pts)
│   ├── rules.pl                           # 16 règles logiques (Cat. A/B/C/D + composite)
│   ├── inference_engine.pl                # Moteur d'inférence global
│   └── explainability.pl                  # XAI — traduction textuelle des alertes
│
├── partie3_ProbLog/                     # Partie 3 — Raisonnement Probabiliste (15 pts)
│   ├── probabilistic_rules.pl             # 10 règles ProbLog avec poids
│   ├── queries.pl                         # 7 requêtes d'inférence sur instances
│   └── rapport_inference_prob.txt         # Résultats d'exécution ProbLog
│
├── partie4_DeepProbLog/                 # Partie 4 — Architecture Neuro-Symbolique (15 pts)
│   ├── neural_model.py                    # MLP PyTorch (6 → 32 → 16 → 8 → 4)
│   ├── deepproblog_model.pl               # Couche neuro-symbolique DeepProbLog
│   ├── train_hybrid.py                    # Script d'entraînement hybride
│   └── model_weights.pth                  # Poids du modèle entraîné
│
└── partie5_Pipeline/                    # Partie 5 — Pipeline & Validation (20 pts)
    ├── main.py                            # Orchestration complète du pipeline
    ├── dataset.csv                        # 50 dossiers synthétiques annotés
    ├── test_pipeline.py                   # Suite de 25+ tests unitaires & intégration
    └── rapport_consolide_landguard.csv    # Rapport de sortie du pipeline


## Exécution

bash
# 1. Depuis la racine du projet, lancer le pipeline complet
cd partie5_Pipeline
python main.py

# 2. Tests
python -m pytest test_pipeline.py -v


> Note : les fichiers Prolog (partie1, partie2, partie3, partie4) doivent tous être
> dans le même répertoire lors de l'exécution, ou les chemins ajustés dans main.py.

## Architecture


Dataset CSV (partie5)
    ↓
[PyTorch MLP] (partie4)     → STANDARD / ATYPIQUE / SPECULATEUR / FRAUDEUR_PROBABLE
    ↓
[SWI-Prolog] (partie2)      → 16 règles logiques A/B/C/D
    ↓
[ProbLog] (partie3)         → quantification de l'incertitude (10 règles)
    ↓
[DeepProbLog] (partie4)     → fusion neuro-symbolique
    ↓
Rapport XAI consolidé       → décision + trace explicable


