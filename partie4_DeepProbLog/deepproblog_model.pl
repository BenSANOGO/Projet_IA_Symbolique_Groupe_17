% =====================================================================
% LandGuard AI - Couche Neuro-Symbolique (DeepProbLog)
% Fichier : deepproblog_model.pl
% =====================================================================

:- use_module(library(deepproblog)).

% ---------------------------------------------------------------------
% 1. Interconnexion et Déclaration du Prédicat Neuronal
% ---------------------------------------------------------------------
% nn(Identifiant_Modele, [Entités/Features], Variable_Sortie, Classes_Cibles)
% Connecte le modèle PyTorch 'fraud_model' pour prédire la classe d'un dossier.
nn(fraud_model, [DossierFeatures], Classe, [standard, atypique, speculateur, fraudeur_probable]).

% ---------------------------------------------------------------------
% 2. Base Métier Fictive / Rappel des Contraintes Structurelles (Prolog)
% ---------------------------------------------------------------------
% Ces prédicats simulent les structures relationnelles de la base de connaissances (Partie 1 & 2).
accaparement_urbain(dossier_critique_01).
accaparement_urbain(X) :- possede_nombreuses_parcelles(X).

conflit_interet_structurel(dossier_suspect_02).

% ---------------------------------------------------------------------
% 3. Règles Hybrides Unifiées (Neuro-Symboliques)
% ---------------------------------------------------------------------

% Règle Hybride 1 : Fraude Systémique Avérée (ML + Contrainte Structurelle)
% S'active si le modèle neuronal prédit 'fraudeur_probable' ET que la couche
% symbolique confirme un accaparement de terres ou violation foncière.
fraude_complete_detectee(Dossier, Features) :-
    fraud_model([Features], fraudeur_probable),
    accaparement_urbain(Dossier).

% Règle Hybride 2 : Spéculation Immobilière Sous Surveillance
% S'active si le réseau classifie le profil comme 'speculateur' alors que le
% dossier est marqué comme atypique au niveau de l'administration.
alerte_speculation_hybride(Dossier, Features) :-
    fraud_model([Features], speculateur),
    conflit_interet_structurel(Dossier).

% ---------------------------------------------------------------------
% 4. Module d'Explicabilité Cross-Layer (XAI)
% ---------------------------------------------------------------------
% Permet d'extraire une trace textuelle claire décortiquant l'impact de la vision 
% du réseau sur l'arbre de décision logique.
expliquer_decision_hybride(Dossier, Features, TraceXAI) :-
    fraude_complete_detectee(Dossier, Features),
    format(string(TraceXAI), "ALERTE NEURO-SYMBOLIQUE [CRITIQUE] : Le dossier ~w est bloqué. Raison : Le réseau de neurones PyTorch a détecté une signature de 'fraudeur_probable', validée structurellement par la règle logique d'Accaparement Urbain.", [Dossier]).

expliquer_decision_hybride(Dossier, Features, TraceXAI) :-
    alerte_speculation_hybride(Dossier, Features),
    format(string(TraceXAI), "ALERTE NEURO-SYMBOLIQUE [ATTENTION] : Le dossier ~w est mis sous surveillance. Raison : Classification neuronale 'speculateur' superposée à un conflit d'intérêt structurel identifié par le moteur Prolog.", [Dossier]).

expliquer_decision_hybride(Dossier, Features, TraceXAI) :-
    \+ fraude_complete_detectee(Dossier, Features),
    \+ alerte_speculation_hybride(Dossier, Features),
    format(string(TraceXAI), "STATUT OK : Le dossier ~w ne présente pas de convergence de risques neuro-symboliques.", [Dossier]).