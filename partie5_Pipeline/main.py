# =====================================================================
# LandGuard AI - Pipeline d'Orchestration Principal
# Fichier : main.py
# =====================================================================

import os
import sys
import platform
import pandas as pd
import torch
from neural_model import LandGuardNeuralModel, predire_classe, normaliser_features

# =====================================================================
# Configuration SWI-Prolog (cross-plateforme)
# =====================================================================

def configurer_swi_prolog():
    """Détecte et configure automatiquement SWI-Prolog selon l'OS."""
    if platform.system() == "Windows":
        prolog_bin = r"C:\Program Files\swipl\bin"
        prolog_home = r"C:\Program Files\swipl"
        if os.path.exists(prolog_bin):
            if hasattr(os, "add_dll_directory"):
                os.add_dll_directory(prolog_bin)
            os.environ['PATH'] = prolog_bin + os.pathsep + os.environ.get('PATH', '')
            os.environ['SWI_HOME_DIR'] = prolog_home
            print(f"[Config] SWI-Prolog Windows détecté : {prolog_home}")
        else:
            print(f"[Warning] SWI-Prolog introuvable à {prolog_bin} — vérifiez votre installation.")
    elif platform.system() in ("Linux", "Darwin"):
        # Sur Linux/macOS : SWI-Prolog installé via apt/brew est directement dans le PATH
        swipl_path = os.popen("which swipl 2>/dev/null").read().strip()
        if swipl_path:
            print(f"[Config] SWI-Prolog détecté : {swipl_path}")
        else:
            print("[Warning] swipl introuvable dans le PATH. Vérifiez : sudo apt install swi-prolog")

configurer_swi_prolog()

try:
    from pyswip import Prolog
    PROLOG_AVAILABLE = True
except (ImportError, OSError) as e:
    print(f"[Warning] PySwip non disponible ({e}). Mode dégradé : inférence neuronale uniquement.")
    PROLOG_AVAILABLE = False


# =====================================================================
# Initialisation du moteur Prolog
# =====================================================================

def initialiser_moteur_prolog() -> object:
    """Charge la base de connaissances et les règles dans SWI-Prolog."""
    if not PROLOG_AVAILABLE:
        return None

    prolog = Prolog()
    # Résolution des chemins relatifs au répertoire du script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    fichiers = [
        "knowledge_base.pl",
        "rules.pl",          # Correction : rule.pl → rules.pl
        "explainability.pl",
        "inference_engine.pl",
    ]
    for f in fichiers:
        chemin = os.path.join(script_dir, f)
        if os.path.exists(chemin):
            prolog.consult(chemin)
            print(f"  [Prolog] Chargé : {chemin}")
        else:
            print(f"  [Warning] Fichier manquant : {chemin}")

    return prolog


def injecter_faits_dossier(prolog, row: pd.Series):
    """
    Injecte les faits Prolog spécifiques à un dossier en fonction de ses features.
    Chaque fait est rétracté après analyse pour éviter la pollution de la base.
    """
    if prolog is None:
        return

    id_dos = row['id_dossier']
    nb_p = int(row['nb_parcelles'])
    freq_r = int(row['frequence_revente'])
    ratio_pv = float(row['ratio_plus_value'])
    nb_liens = int(row['nb_liens_reseau'])
    tel_partage = int(row['partage_telephone'])
    contexte = str(row['type_contexte'])

    # Déclarer l'acteur comme citoyen
    prolog.assertz(f"citoyen({id_dos})")

    # Injection des parcelles urbaines (accaparement)
    for i in range(nb_p):
        prolog.assertz(f"parcelle_urbaine(p_{id_dos}_{i})")
        prolog.assertz(f"possede({id_dos}, p_{id_dos}_{i})")

    # Flags spéculation
    if freq_r >= 3 or ratio_pv >= 2.5:
        prolog.assertz(f"revente_rapide_marquee({id_dos})")
    if ratio_pv >= 2.0:
        prolog.assertz(f"plus_value_excessive({id_dos})")
    if freq_r == 0 and ratio_pv < 1.3:
        prolog.assertz(f"non_mise_en_valeur({id_dos})")
    if freq_r >= 2:
        prolog.assertz(f"acquisition_recente({id_dos})")

    # Indicateur de prête-nom (téléphone partagé)
    if tel_partage == 1:
        complice = f"{id_dos}_compl"
        prolog.assertz(f"citoyen({complice})")
        prolog.assertz(f"partage_telephone({id_dos}, {complice})")
        prolog.assertz(f"vend_a({id_dos}, {complice})")

    # Contexte réseau circulaire
    if contexte == "reseau_circulaire" and nb_liens >= 4:
        b = f"{id_dos}_b"
        c = f"{id_dos}_c"
        prolog.assertz(f"citoyen({b})")
        prolog.assertz(f"citoyen({c})")
        prolog.assertz(f"vend_a({id_dos}, {b})")
        prolog.assertz(f"vend_a({b}, {c})")
        prolog.assertz(f"vend_a({c}, {id_dos})")


def retirer_faits_dossier(prolog, row: pd.Series):
    """Nettoie tous les faits injectés pour un dossier donné."""
    if prolog is None:
        return

    id_dos = row['id_dossier']
    nb_p   = int(row['nb_parcelles'])
    tel    = int(row['partage_telephone'])
    ctx    = str(row['type_contexte'])

    prolog.retract(f"citoyen({id_dos})")
    for i in range(nb_p):
        try:
            prolog.retract(f"parcelle_urbaine(p_{id_dos}_{i})")
            prolog.retract(f"possede({id_dos}, p_{id_dos}_{i})")
        except Exception:
            pass

    for pred in ["revente_rapide_marquee", "plus_value_excessive",
                 "non_mise_en_valeur", "acquisition_recente"]:
        try:
            prolog.retract(f"{pred}({id_dos})")
        except Exception:
            pass

    if tel == 1:
        complice = f"{id_dos}_compl"
        for pred in [f"citoyen({complice})",
                     f"partage_telephone({id_dos}, {complice})",
                     f"vend_a({id_dos}, {complice})"]:
            try:
                prolog.retract(pred)
            except Exception:
                pass

    if ctx == "reseau_circulaire":
        for actor in [f"{id_dos}_b", f"{id_dos}_c"]:
            try:
                prolog.retract(f"citoyen({actor})")
            except Exception:
                pass
        for pred in [f"vend_a({id_dos}, {id_dos}_b)",
                     f"vend_a({id_dos}_b, {id_dos}_c)",
                     f"vend_a({id_dos}_c, {id_dos})"]:
            try:
                prolog.retract(pred)
            except Exception:
                pass


def interroger_moteur_symbolique(prolog, id_dos: str) -> tuple:
    """Interroge le moteur Prolog et retourne (alerte: bool, trace: str, regle: str)."""
    if prolog is None:
        return False, "Mode dégradé — moteur Prolog indisponible.", "N/A"

    try:
        results = list(prolog.query(f"analyser_entite({id_dos}, ID_Regle, TraceXAI)"))
        if results:
            r = results[0]
            trace  = r['TraceXAI']
            regle  = r['ID_Regle']
            if isinstance(trace, bytes):
                trace = trace.decode('utf-8')
            if isinstance(regle, bytes):
                regle = regle.decode('utf-8')
            return True, trace, str(regle)
    except Exception as e:
        return False, f"Erreur moteur Prolog : {e}", "ERREUR"

    return False, "Aucune anomalie structurelle détectée par le moteur symbolique.", "AUCUNE"


# =====================================================================
# Pipeline principal
# =====================================================================

def executer_pipeline_complet(chemin_dataset: str = None):
    print("=" * 65)
    print("      LANDGUARD NEURO-SYMBOLIC AI — PIPELINE D'ANALYSE")
    print("=" * 65)

    # Résolution des chemins relatifs au répertoire du script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    if chemin_dataset is None:
        chemin_dataset = os.path.join(script_dir, "dataset.csv")
    elif not os.path.isabs(chemin_dataset):
        chemin_dataset = os.path.join(script_dir, chemin_dataset)

    # --- 1. Initialisation ---
    print("\n[1] Initialisation des composants...")
    prolog = initialiser_moteur_prolog()

    model = LandGuardNeuralModel()
    poids_path = os.path.join(script_dir, "model_weights.pth")
    if os.path.exists(poids_path):
        model.load_state_dict(torch.load(poids_path, weights_only=True))
        print("  [PyTorch] Poids pré-entraînés chargés.")
    else:
        print("  [PyTorch] Poids initiaux utilisés (model_weights.pth absent).")
    model.eval()

    # --- 2. Chargement du dataset ---
    if not os.path.exists(chemin_dataset):
        print(f"[ERREUR] Dataset introuvable : {chemin_dataset}")
        return

    df = pd.read_csv(chemin_dataset)
    print(f"  [Dataset] {len(df)} dossiers chargés depuis '{chemin_dataset}'.\n")

    rapports = []

    print("[2] Analyse Neuro-Symbolique en cours...")
    print("-" * 65)

    for _, row in df.iterrows():
        id_dos = row['id_dossier']

        # Inférence neuronale
        raw_features = [
            float(row['nb_parcelles']),
            float(row['frequence_revente']),
            float(row['ratio_plus_value']),
            float(row['nb_liens_reseau']),
            float(row['partage_telephone']),
            float(row['age_premier_achat']),
        ]
        classe_neurale, prob_dict = predire_classe(model, raw_features, normaliser=True)

        # Injection des faits Prolog + interrogation symbolique
        injecter_faits_dossier(prolog, row)
        alerte_symbolique, trace_xai, regle_id = interroger_moteur_symbolique(prolog, id_dos)
        retirer_faits_dossier(prolog, row)

        # Décision unifiée
        if alerte_symbolique:
            decision = "REJETÉ / ALERTE FRAUDE"
        elif classe_neurale in ("FRAUDEUR_PROBABLE", "SPECULATEUR"):
            decision = f"SUSPENDU ({classe_neurale} détecté par réseau neuronal)"
            if trace_xai == "Aucune anomalie structurelle détectée par le moteur symbolique.":
                trace_xai = (
                    f"Alerte déclenchée uniquement par classification comportementale "
                    f"PyTorch (classe={classe_neurale}). En attente de confirmation symbolique."
                )
        else:
            decision = "APPROUVÉ"

        rapports.append({
            "Dossier":             id_dos,
            "Contexte":            row['type_contexte'],
            "Étiquette_Réelle":    row['etiquette_cible'],
            "Prédiction_Neurale":  classe_neurale,
            "Prob_Standard":       prob_dict['STANDARD'],
            "Prob_Atypique":       prob_dict['ATYPIQUE'],
            "Prob_Speculateur":    prob_dict['SPECULATEUR'],
            "Prob_Fraudeur":       prob_dict['FRAUDEUR_PROBABLE'],
            "Règle_Symbolique":    regle_id,
            "Décision_Unifiée":    decision,
            "Trace_XAI":           trace_xai,
        })

        statut = "✗ ALERTE" if "REJETÉ" in decision or "SUSPENDU" in decision else "✓ OK"
        print(f"  {statut} | {id_dos:10s} | Neural={classe_neurale:20s} | Décision={decision[:35]}")

    # --- 3. Export du rapport ---
    df_report = pd.DataFrame(rapports)
    rapport_path = os.path.join(script_dir, "rapport_consolide_landguard.csv")
    df_report.to_csv(rapport_path, index=False, encoding='utf-8-sig')

    # Statistiques finales
    n_alerte = sum(1 for r in rapports if "REJETÉ" in r["Décision_Unifiée"] or "SUSPENDU" in r["Décision_Unifiée"])
    print("\n" + "=" * 65)
    print(f"[3] Rapport exporté : {rapport_path}")
    print(f"    Dossiers analysés : {len(rapports)}")
    print(f"    Alertes générées  : {n_alerte}")
    print(f"    Dossiers approuvés: {len(rapports) - n_alerte}")
    print("=" * 65)

    return df_report


if __name__ == "__main__":
    executer_pipeline_complet()
