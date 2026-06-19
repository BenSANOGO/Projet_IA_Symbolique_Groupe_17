# =====================================================================
# LandGuard AI - Module Neuronal (PyTorch)
# Fichier : neural_model.py
# =====================================================================

import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np

# Labels des classes (ordre stable — correspondance DeepProbLog)
CLASSES = ['STANDARD', 'ATYPIQUE', 'SPECULATEUR', 'FRAUDEUR_PROBABLE']

# Statistiques de normalisation (calculées sur le dataset synthétique)
# [nb_parcelles, frequence_revente, ratio_plus_value, nb_liens_reseau, partage_telephone, age_premier_achat]
FEATURE_MEANS = torch.tensor([1.88, 1.02, 1.62, 1.22, 0.06, 37.5], dtype=torch.float32)
FEATURE_STDS  = torch.tensor([1.50, 1.60, 1.10, 1.60, 0.24, 9.0],  dtype=torch.float32)


class LandGuardNeuralModel(nn.Module):
    """
    Réseau de neurones multicouche (MLP) pour la classification comportementale
    d'un acteur foncier en 4 classes : STANDARD, ATYPIQUE, SPECULATEUR, FRAUDEUR_PROBABLE.

    Entrée (6 features) :
      - nb_parcelles       : nombre total de parcelles détenues
      - frequence_revente  : nombre de reventas réalisées
      - ratio_plus_value   : ratio prix_revente / prix_achat
      - nb_liens_reseau    : nombre de liens sociaux (famille/finance)
      - partage_telephone  : indicateur binaire (0/1)
      - age_premier_achat  : âge lors du premier achat foncier

    Sortie : log-probabilités sur 4 classes (log_softmax, requis par DeepProbLog)
    """

    def __init__(self, input_dim: int = 6, num_classes: int = 4):
        super(LandGuardNeuralModel, self).__init__()
        # Architecture MLP avec régularisation
        self.fc1      = nn.Linear(input_dim, 32)
        self.bn1      = nn.BatchNorm1d(32)
        self.fc2      = nn.Linear(32, 16)
        self.bn2      = nn.BatchNorm1d(16)
        self.fc3      = nn.Linear(16, 8)
        self.fc4      = nn.Linear(8, num_classes)
        self.dropout  = nn.Dropout(0.25)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        if x.dim() == 1:
            x = x.unsqueeze(0)  # Ajout dimension batch si entrée unique
        x = F.relu(self.bn1(self.fc1(x)))
        x = self.dropout(x)
        x = F.relu(self.bn2(self.fc2(x)))
        x = self.dropout(x)
        x = F.relu(self.fc3(x))
        # log_softmax requis par DeepProbLog pour la propagation probabiliste
        return F.log_softmax(self.fc4(x), dim=-1)


def normaliser_features(raw_features: list) -> torch.Tensor:
    """
    Normalise un vecteur brut de 6 features (z-score).
    Utilisée par main.py avant l'inférence.
    """
    t = torch.tensor(raw_features, dtype=torch.float32)
    return (t - FEATURE_MEANS) / (FEATURE_STDS + 1e-8)


def predire_classe(model: LandGuardNeuralModel,
                   raw_features: list,
                   normaliser: bool = True) -> tuple:
    """
    Effectue une inférence sur un seul vecteur de features.

    Args:
        model         : instance de LandGuardNeuralModel (en mode eval)
        raw_features  : liste de 6 valeurs numériques brutes
        normaliser    : si True, applique la normalisation z-score

    Returns:
        (classe_predite: str, probabilites: dict)
    """
    model.eval()
    with torch.no_grad():
        if normaliser:
            features = normaliser_features(raw_features)
        else:
            features = torch.tensor(raw_features, dtype=torch.float32)

        log_probs = model(features)
        probs     = torch.exp(log_probs).squeeze()
        idx_pred  = torch.argmax(probs).item()
        classe    = CLASSES[idx_pred]
        prob_dict = {c: round(probs[i].item(), 4) for i, c in enumerate(CLASSES)}

    return classe, prob_dict


def sauvegarder_modele_initial(chemin_sortie: str = "model_weights.pth"):
    """Génère un fichier de poids initialisé aléatoirement pour démarrer le pipeline."""
    model = LandGuardNeuralModel()
    torch.save(model.state_dict(), chemin_sortie)
    print(f"[PyTorch] Poids initiaux sauvegardés : {chemin_sortie}")


if __name__ == "__main__":
    sauvegarder_modele_initial()

    # --- Test rapide de la fonction de prédiction ---
    model = LandGuardNeuralModel()
    exemple_fraudeur = [6.0, 4.0, 3.9, 5.0, 1.0, 27.0]  # dos_50
    exemple_standard = [1.0, 0.0, 1.0, 0.0, 0.0, 35.0]   # dos_01

    print("\n[Test] Dossier dos_50 (fraude composite) :")
    classe, probs = predire_classe(model, exemple_fraudeur)
    print(f"  Classe prédite : {classe} | Probabilités : {probs}")

    print("\n[Test] Dossier dos_01 (standard) :")
    classe, probs = predire_classe(model, exemple_standard)
    print(f"  Classe prédite : {classe} | Probabilités : {probs}")
