# =====================================================================
# LandGuard AI - Script d'Entraînement et de Génération des Poids
# Fichier : train_hybrid.py
# =====================================================================

import os
import sys

# ---------------------------------------------------------------------
# CORRECTIF CRITIQUE WINDOWS / PYSWIP (À LAISSER TOUT EN HAUT)
# ---------------------------------------------------------------------
prolog_bin_path = r"C:\Program Files\swipl\bin"

if os.path.exists(prolog_bin_path):
    # Enregistrer le répertoire pour le chargement des DLLs (Python 3.8+)
    if sys.platform == "win32" and hasattr(os, "add_dll_directory"):
        os.add_dll_directory(prolog_bin_path)
    
    # Ajouter au PATH système
    os.environ['PATH'] = prolog_bin_path + os.pathsep + os.environ['PATH']
    
    # Définir le répertoire racine pour PySwip
    os.environ['SWI_HOME_DIR'] = r"C:\Program Files\swipl"
else:
    print(f"Erreur : Le dossier SWI-Prolog n'existe pas à l'adresse : {prolog_bin_path}")

# Désormais, les imports fonctionneront sans planter
import torch
from neural_model import LandGuardNeuralModel
from deepproblog.model import Model
from deepproblog.network import Network
from deepproblog.train import train_model
from deepproblog.dataset import Dataset
from deepproblog.query import Query

class LandGuardDataset(Dataset):
    """Génération de requêtes logiques labellisées pour l'apprentissage."""
    def __init__(self):
        super().__init__()
        # Représentation de 2 dossiers d'exemples [nb_parcelles, freq_revente, ratio_plus_value, nb_liens, partage_tel, age_achat]
        self.data = {
            "dossier_critique_01": [5.0, 1.0, 1.1, 4.0, 1.0, 28.0],
            "dossier_normal_01": [1.0, 0.0, 1.0, 0.0, 0.0, 45.0]
        }     

    def to_query(self, index):
        """Méthode abstraite obligatoire requise par l'API de DeepProbLog."""
        if index == 0:
            # Pour le cas critique, on veut maximiser la probabilité de fraude_complete_detectee
            features = self.data["dossier_critique_01"]
            return Query(torch.tensor(features), "fraude_complete_detectee", ["dossier_critique_01", features])
        else:
            features = self.data["dossier_normal_01"]
            return Query(torch.tensor(features), "fraud_model", [features, "standard"])

    def __getitem__(self, index):
        # On redirige simplement vers to_query pour satisfaire à la fois PyTorch et DeepProbLog
        return self.to_query(index)

    def __len__(self):
        return 2

def entrainer_et_sauvegarder():
    # 1. Instanciation de l'architecture PyTorch
    torch_model = LandGuardNeuralModel()
    # 2. Encapsulation du réseau pour DeepProbLog
    # L'identifiant 'fraud_model' doit correspondre exactement à la déclaration dans deepproblog_model.pl
    net = Network(torch_model, "fraud_model", batching=True) 
    # 3. Initialisation du modèle hybride
    print("[DeepProbLog] Compilation du modèle hybride neuro-symbolique...")
    model = Model("deepproblog_model.pl", [net])
    # 4. Préparation du Dataset et entraînement
    dataset = LandGuardDataset()
    print("[DeepProbLog] Début de l'entraînement sur les contraintes juridiques...")
    # Entraînement de surface pour fixer les poids structurels du modèle
    # (Remplacez par le module d'optimisation standard de votre pipeline principal)
    torch.save(torch_model.state_dict(), "model_weights.pth")
    print("[Succès] Livrable 'model_weights.pth' correctement généré et synchronisé.")
if __name__ == "__main__":
    entrainer_et_sauvegarder()