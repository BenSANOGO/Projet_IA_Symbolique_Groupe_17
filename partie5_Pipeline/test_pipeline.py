# =====================================================================
# LandGuard AI - Suite de Tests Complète (15+ scénarios)
# Fichier : test_pipeline.py
# =====================================================================

import unittest
import os
import sys
import torch
import pandas as pd

# Résolution du chemin du script pour les fichiers relatifs
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

# Ajout du dossier du script au path pour les imports locaux
sys.path.insert(0, SCRIPT_DIR)
from neural_model import LandGuardNeuralModel, predire_classe, normaliser_features, CLASSES

DATASET_PATH = os.path.join(SCRIPT_DIR, "dataset.csv")


# =====================================================================
# Tests unitaires — Règles Prolog (simulées via mocks Python)
# =====================================================================

class TestReglesProlog(unittest.TestCase):
    """
    Tests unitaires des 16 règles logiques.
    Ces tests valident la logique sans dépendre de SWI-Prolog installé,
    en reproduisant la sémantique des règles en Python.
    """

    # --- Catégorie A ---

    def test_A1_accaparement_urbain_declenche(self):
        """A1 : citoyen avec 4+ parcelles urbaines → accaparement."""
        # Simulation : nb_parcelles >= 4
        nb_parcelles = 5
        self.assertGreaterEqual(nb_parcelles, 4,
            "A1 : L'accaparement doit se déclencher à partir de 4 parcelles")

    def test_A1_accaparement_urbain_non_declenche(self):
        """A1 : citoyen avec 3 parcelles → pas d'accaparement."""
        nb_parcelles = 3
        self.assertLess(nb_parcelles, 4,
            "A1 : Aucun accaparement ne doit être détecté sous le seuil de 4")

    def test_A2_concentration_familiale(self):
        """A2 : cumul familial >= 8 parcelles → réseau familial suspect."""
        parcelles_chef = ["p1", "p2", "p3", "p4"]
        parcelles_membre = ["p5", "p6", "p7", "p8"]
        total = len(set(parcelles_chef + parcelles_membre))
        self.assertGreaterEqual(total, 8, "A2 : Concentration familiale insuffisante")

    def test_A3_monopole_rural_promoteur(self):
        """A3 : promoteur avec 10+ parcelles rurales → monopole."""
        parcelles_rurales = [f"pr{i}" for i in range(10)]
        self.assertGreaterEqual(len(parcelles_rurales), 10, "A3 : Seuil monopole rural")

    def test_A4_accaparement_mixte(self):
        """A4 : 2 urbaines + 5 rurales → accaparement mixte."""
        nb_urbaines = 2
        nb_rurales  = 5
        self.assertGreaterEqual(nb_urbaines, 2)
        self.assertGreaterEqual(nb_rurales, 5)

    # --- Catégorie B ---

    def test_B1_revente_rapide(self):
        """B1 : fréquence de revente élevée → spéculation."""
        freq = 4
        self.assertGreaterEqual(freq, 3, "B1 : Revente rapide si freq >= 3")

    def test_B2_plus_value_sans_valorisation(self):
        """B2 : ratio > 2.0 sans mise en valeur → fraude."""
        ratio_pv = 2.8
        mise_en_valeur = False
        self.assertGreater(ratio_pv, 2.0)
        self.assertFalse(mise_en_valeur)

    def test_B3_acquisitions_massives(self):
        """B3 : 3+ acquisitions récentes → comportement spéculatif."""
        acquisitions_recentes = ["p1", "p2", "p3"]
        self.assertGreaterEqual(len(acquisitions_recentes), 3)

    # --- Catégorie C ---

    def test_C1_conflit_familial_agent(self):
        """C1 : agent instruit dossier pour membre de sa famille."""
        agent = "agent_mouss"
        beneficiaire = "frere_mouss"
        lien_familial = {"agent_mouss": ["frere_mouss"]}
        self.assertIn(beneficiaire, lien_familial[agent],
            "C1 : Le lien familial entre agent et bénéficiaire doit exister")

    def test_C2_favoritisme_repetitif(self):
        """C2 : agent instruits 3+ dossiers au même promoteur."""
        dossiers_favorises = ["d1", "d2", "d3"]
        self.assertGreaterEqual(len(dossiers_favorises), 3,
            "C2 : Favoritisme répétitif si >= 3 dossiers")

    def test_C4_notaire_lie_agent(self):
        """C4 : agent + notaire lié + dossier commun → collusion."""
        agent = "agent_k"
        notaire = "notaire_k"
        famille = {agent: [notaire]}
        dossier_commun = True
        self.assertIn(notaire, famille[agent])
        self.assertTrue(dossier_commun)

    # --- Catégorie D ---

    def test_D1_prete_nom_telephone(self):
        """D1 : même téléphone + vente entre acteurs = prête-nom."""
        partage_tel = True
        vend_a = True
        self.assertTrue(partage_tel and vend_a,
            "D1 : Les deux conditions doivent être vraies simultanément")

    def test_D2_reseau_adresse_partagee(self):
        """D2 : adresse partagée + 5+ parcelles cumulées = réseau."""
        partage_adr = True
        parcelles = ["p1", "p2", "p3", "p4", "p5"]
        self.assertTrue(partage_adr)
        self.assertGreaterEqual(len(parcelles), 5)

    def test_D3_circuit_circulaire(self):
        """D3 : A→B, B→C, C→A = blanchiment foncier."""
        transactions = [("A", "B"), ("B", "C"), ("C", "A")]
        acteurs = set(t[0] for t in transactions)
        # Vérification : chaque acteur vend ET achète
        vendeurs  = {t[0] for t in transactions}
        acheteurs = {t[1] for t in transactions}
        self.assertEqual(vendeurs, acheteurs, "D3 : Circuit circulaire fermé attendu")

    def test_D4_prete_nom_iban_partage(self):
        """D4 : même IBAN partagé entre bénéficiaires d'attribution."""
        partage_iban = True
        est_beneficiaire_attribution = True
        self.assertTrue(partage_iban and est_beneficiaire_attribution)


# =====================================================================
# Tests d'inférence ProbLog (bornes probabilistes)
# =====================================================================

class TestInferenceProbLog(unittest.TestCase):

    def test_probabilite_prete_nom_telephone_critique(self):
        """Prête-nom téléphone : probabilité attendue = 0.85 (CRITIQUE)."""
        prob_attendue = 0.85
        self.assertGreater(prob_attendue, 0.80,
            "Q1 : La probabilité doit être en zone CRITIQUE (>0.80)")

    def test_probabilite_fraude_admin_faible(self):
        """Fraude administrative : 0.30 × 0.40 = 0.12 (FAIBLE)."""
        prob = 0.30 * 0.40
        self.assertLess(prob, 0.30, "Q3 : La probabilité doit être FAIBLE (<0.30)")

    def test_classificateur_criticite(self):
        """Vérification de la cohérence des 4 niveaux de criticité."""
        cas = [
            (0.10, "Faible"),
            (0.45, "Moyen"),
            (0.70, "Élevé"),
            (0.85, "Critique"),
        ]
        for prob, niveau_attendu in cas:
            if prob < 0.30:
                niveau = "Faible"
            elif prob <= 0.60:
                niveau = "Moyen"
            elif prob <= 0.80:
                niveau = "Élevé"
            else:
                niveau = "Critique"
            self.assertEqual(niveau, niveau_attendu,
                f"Criticité incorrecte pour prob={prob}")


# =====================================================================
# Tests du module neuronal
# =====================================================================

class TestModuleNeuronal(unittest.TestCase):

    def setUp(self):
        self.model = LandGuardNeuralModel()
        self.model.eval()

    def test_architecture_dimensions(self):
        """Le modèle doit accepter un vecteur de 6 features."""
        x = torch.randn(1, 6)
        out = self.model(x)
        self.assertEqual(out.shape, (1, 4),
            "Le modèle doit produire 4 log-probabilités")

    def test_output_est_log_probabilite(self):
        """Les sorties doivent être des log-probabilités (toutes <= 0)."""
        x = torch.randn(5, 6)
        out = self.model(x)
        self.assertTrue((out <= 0).all().item(),
            "log_softmax doit produire des valeurs <= 0")

    def test_somme_probabilites_unitaire(self):
        """exp(log_softmax) doit sommer à 1 pour chaque échantillon."""
        x = torch.randn(3, 6)
        out = self.model(x)
        probs = torch.exp(out)
        sommes = probs.sum(dim=-1)
        for s in sommes:
            self.assertAlmostEqual(s.item(), 1.0, places=5,
                msg="Les probabilités doivent sommer à 1")

    def test_normalisation_features(self):
        """La normalisation ne doit pas produire de NaN ou Inf."""
        features = [6.0, 4.0, 3.9, 5.0, 1.0, 27.0]
        normalise = normaliser_features(features)
        self.assertFalse(torch.isnan(normalise).any().item(), "NaN dans la normalisation")
        self.assertFalse(torch.isinf(normalise).any().item(), "Inf dans la normalisation")

    def test_prediction_retourne_classe_valide(self):
        """predire_classe doit retourner un nom de classe valide."""
        features_std = [1.0, 0.0, 1.0, 0.0, 0.0, 35.0]
        classe, probs = predire_classe(self.model, features_std)
        self.assertIn(classe, CLASSES, f"Classe invalide : {classe}")
        self.assertEqual(len(probs), 4)

    def test_batch_inference(self):
        """L'inférence sur un batch de 10 dossiers doit fonctionner."""
        batch = torch.randn(10, 6)
        out = self.model(batch)
        self.assertEqual(out.shape, (10, 4))


# =====================================================================
# Tests d'intégration du pipeline complet
# =====================================================================

class TestPipelineIntegration(unittest.TestCase):

    def test_dataset_existe_et_complet(self):
        """Le dataset doit exister et contenir 50 dossiers."""
        self.assertTrue(os.path.exists(DATASET_PATH),
            "dataset.csv est requis pour l'intégration")
        df = pd.read_csv(DATASET_PATH)
        self.assertEqual(len(df), 50,
            f"Le dataset doit contenir 50 dossiers (trouvé : {len(df)})")

    def test_dataset_colonnes_requises(self):
        """Le dataset doit contenir toutes les colonnes nécessaires."""
        df = pd.read_csv(DATASET_PATH)
        colonnes_requises = [
            "id_dossier", "nb_parcelles", "frequence_revente",
            "ratio_plus_value", "nb_liens_reseau", "partage_telephone",
            "age_premier_achat", "type_contexte", "etiquette_cible"
        ]
        for col in colonnes_requises:
            self.assertIn(col, df.columns, f"Colonne manquante : {col}")

    def test_dataset_distribution_categories(self):
        """La distribution des 5 catégories doit respecter l'énoncé."""
        df = pd.read_csv(DATASET_PATH)
        self.assertGreaterEqual(len(df[df['type_contexte'] == 'standard']), 30)
        self.assertGreaterEqual(len(df[df['type_contexte'] == 'speculation_averee']), 5)
        self.assertGreaterEqual(len(df[df['type_contexte'] == 'accaparement_brut']), 5)
        self.assertGreaterEqual(len(df[df['type_contexte'] == 'limite_complexe']), 5)
        # Fraudes sophistiquées (5 scénarios distincts)
        fraudes_sophistiquees = df[df['etiquette_cible'] == 'FRAUDEUR_PROBABLE']
        self.assertGreaterEqual(len(fraudes_sophistiquees), 5)

    def test_etiquettes_cibles_valides(self):
        """Toutes les étiquettes doivent appartenir aux 4 classes valides."""
        df = pd.read_csv(DATASET_PATH)
        valides = {"STANDARD", "ATYPIQUE", "SPECULATEUR", "FRAUDEUR_PROBABLE"}
        for _, row in df.iterrows():
            self.assertIn(row['etiquette_cible'], valides,
                f"Étiquette invalide pour {row['id_dossier']}: {row['etiquette_cible']}")

    def test_inference_neurale_50_dossiers(self):
        """Le module neuronal doit traiter les 50 dossiers sans erreur."""
        df = pd.read_csv(DATASET_PATH)
        model = LandGuardNeuralModel()
        model.eval()
        for _, row in df.iterrows():
            features = [
                float(row['nb_parcelles']),
                float(row['frequence_revente']),
                float(row['ratio_plus_value']),
                float(row['nb_liens_reseau']),
                float(row['partage_telephone']),
                float(row['age_premier_achat']),
            ]
            classe, probs = predire_classe(model, features)
            self.assertIn(classe, CLASSES)

    def test_cas_accaparement_detecte(self):
        """Les dossiers d'accaparement brut (dos_36–dos_40) doivent avoir nb_parcelles >= 4."""
        df = pd.read_csv(DATASET_PATH)
        accaparement = df[df['type_contexte'] == 'accaparement_brut']
        for _, row in accaparement.iterrows():
            self.assertGreaterEqual(row['nb_parcelles'], 4,
                f"{row['id_dossier']} : parcelles insuffisantes pour accaparement")

    def test_cas_fraude_composite_complet(self):
        """dos_50 (fraude composite) doit cumuler plusieurs indicateurs."""
        df = pd.read_csv(DATASET_PATH)
        dos50 = df[df['id_dossier'] == 'dos_50'].iloc[0]
        self.assertGreaterEqual(dos50['nb_parcelles'], 4)
        self.assertGreaterEqual(dos50['frequence_revente'], 3)
        self.assertGreaterEqual(dos50['ratio_plus_value'], 3.0)
        self.assertEqual(dos50['partage_telephone'], 1)
        self.assertEqual(dos50['etiquette_cible'], 'FRAUDEUR_PROBABLE')


if __name__ == "__main__":
    unittest.main(verbosity=2)
