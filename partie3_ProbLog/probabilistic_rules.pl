% =====================================================================
% LandGuard AI - Règles Probabilistes (ProbLog)
% Fichier : probabilistic_rules.pl
% =====================================================================

% =====================================================================
% 1. Faits Probabilistes — Poids a priori (Incertitude terrain)
% =====================================================================

% Prête-nom par téléphone partagé avec transaction directe (très fiable)
0.85::indice_prete_nom_telephone(X, Y) :- partage_telephone(X, Y), vend_a(X, Y).

% Prête-nom par adresse partagée (légèrement moins fiable)
0.70::indice_prete_nom_adresse(X, Y) :- partage_adresse(X, Y), vend_a(X, Y).

% Prête-nom via IBAN partagé (indicateur financier fort)
0.80::indice_prete_nom_iban(X, Y) :- partage_iban(X, Y), beneficiaire(X, _).

% Comportement spéculateur : revente rapide + plus-value excessive
0.75::comportement_speculateur(X) :- revente_rapide_marquee(X), plus_value_excessive(X).

% Spéculateur avec acquisition massive récente
0.70::speculateur_actif(X) :- revente_rapide_marquee(X), acquisition_recente(X).

% Notaire suspect via lien familial avec agent public traitant
0.65::notaire_suspect_liaison(N, D) :-
    notaire(N), implique_dans(N, D),
    lien_familial(Agent, N), agent_public(Agent).

% Altération documentaire sur le terrain (bruit de fond)
0.30::document_foncier_altere(Dossier).

% Témoignage de voisinage contesté (incertitude locale)
0.40::temoignage_voisinage_conteste(Parcelle).

% Conflit d'intérêt indirect via lien financier
0.60::conflit_financier_indirect(Agent, Dossier) :-
    agent_public(Agent), traite(Agent, Dossier),
    beneficiaire(Tiers, Dossier), lien_financier(Agent, Tiers).

% Réseau familial de multi-propriété (cumul familial)
0.65::reseau_familial_suspect(X) :-
    citoyen(X), lien_familial(X, Y), citoyen(Y),
    possede(X, _), possede(Y, _).

% =====================================================================
% 2. Règles d'Inférence Probabilistes Complexes
% =====================================================================

% Suspicion de prête-nom : combine plusieurs canaux
suspect_prete_nom(X, Y) :- indice_prete_nom_telephone(X, Y).
suspect_prete_nom(X, Y) :- indice_prete_nom_adresse(X, Y).
suspect_prete_nom(X, Y) :- indice_prete_nom_iban(X, Y).

% Risque de fraude documentaire et administrative
fraude_administrative(Dossier) :-
    concerne_dossier(Dossier, Parcelle),
    document_foncier_altere(Dossier),
    temoignage_voisinage_conteste(Parcelle).

% Spéculateur immobilier avec double signal
speculateur_confirme(X) :-
    comportement_speculateur(X),
    speculateur_actif(X).

% Fraude systémique composite (multi-facteurs probabilistes)
fraude_systemique_suspecte(X, Dossier) :-
    notaire_suspect_liaison(_, Dossier),
    comportement_speculateur(X),
    beneficiaire(X, Dossier).

% Fraude réseau familial + adresse partagée (schéma complexe)
fraude_reseau_familial(X, Y) :-
    reseau_familial_suspect(X),
    suspect_prete_nom(X, Y).

% Fraude composite maximale (neuronal + logique)
fraude_maximale_composite(X, Dossier) :-
    fraude_systemique_suspecte(X, Dossier),
    conflit_financier_indirect(_, Dossier).

% =====================================================================
% 3. Échelle de Criticité du Risque (4 Niveaux)
% =====================================================================
% Faible (< 0.30), Moyen (0.30 - 0.60), Élevé (0.60 - 0.80), Critique (> 0.80)

classifier_criticite(Prob, 'Faible')   :- Prob < 0.30.
classifier_criticite(Prob, 'Moyen')    :- Prob >= 0.30, Prob =< 0.60.
classifier_criticite(Prob, 'Élevé')    :- Prob > 0.60, Prob =< 0.80.
classifier_criticite(Prob, 'Critique') :- Prob > 0.80.
