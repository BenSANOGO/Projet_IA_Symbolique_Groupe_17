% =====================================================================
% LandGuard AI - Moteur d'Inférence Global
% Fichier : inference_engine.pl
% =====================================================================

:- ensure_loaded(explainability).

% =====================================================================
% Point d'entrée principal : analyse toutes les règles sur une entité
% =====================================================================
analyser_entite(Entite, ID_Regle, TraceXAI) :-
    % --- Catégorie A : Accaparement ---
    (regle_a1(Entite), ID_Regle = regle_a1,
     formater_justification(regle_a1, [Entite], TraceXAI))
    ;
    (regle_a2(Entite), ID_Regle = regle_a2,
     formater_justification(regle_a2, [Entite], TraceXAI))
    ;
    (regle_a3(Entite), ID_Regle = regle_a3,
     formater_justification(regle_a3, [Entite], TraceXAI))
    ;
    (regle_a4(Entite), ID_Regle = regle_a4,
     formater_justification(regle_a4, [Entite], TraceXAI))
    ;
    % --- Catégorie B : Spéculation ---
    (regle_b3(Entite), ID_Regle = regle_b3,
     formater_justification(regle_b3, [Entite], TraceXAI))
    ;
    % --- Catégorie C : Conflits d'intérêts ---
    (regle_c2(Entite, Promoteur), ID_Regle = regle_c2,
     formater_justification(regle_c2, [Entite, Promoteur], TraceXAI)).

% Analyse d'une paire d'acteurs (pour D1, D2, D4, C1, C3)
analyser_paire(ActeurA, ActeurB, ID_Regle, TraceXAI) :-
    (regle_d1(ActeurA, ActeurB), ID_Regle = regle_d1,
     formater_justification(regle_d1, [ActeurA, ActeurB], TraceXAI))
    ;
    (regle_d2(ActeurA, ActeurB), ID_Regle = regle_d2,
     formater_justification(regle_d2, [ActeurA, ActeurB], TraceXAI))
    ;
    (regle_d4(ActeurA, ActeurB), ID_Regle = regle_d4,
     formater_justification(regle_d4, [ActeurA, ActeurB], TraceXAI)).

% Analyse d'une triplet agent/bénéficiaire/dossier (C1, C3, C4)
analyser_conflit(Agent, Tiers, Dossier, ID_Regle, TraceXAI) :-
    (regle_c1(Agent, Tiers, Dossier), ID_Regle = regle_c1,
     formater_justification(regle_c1, [Agent, Tiers, Dossier], TraceXAI))
    ;
    (regle_c3(Agent, Tiers, Dossier), ID_Regle = regle_c3,
     formater_justification(regle_c3, [Agent, Tiers, Dossier], TraceXAI))
    ;
    (regle_c4(Agent, Tiers, Dossier), ID_Regle = regle_c4,
     formater_justification(regle_c4, [Agent, Tiers, Dossier], TraceXAI)).

% Analyse d'un triplet transactionnel circulaire (D3)
analyser_reseau(A, B, C, ID_Regle, TraceXAI) :-
    regle_d3(A, B, C),
    ID_Regle = regle_d3,
    formater_justification(regle_d3, [A, B, C], TraceXAI).

% Analyse spéculation sur parcelle (B1, B2, B4)
analyser_speculation(Acteur, Parcelle, ID_Regle, TraceXAI) :-
    (regle_b2(Acteur, Parcelle), ID_Regle = regle_b2,
     formater_justification(regle_b2, [Acteur, Parcelle], TraceXAI))
    ;
    (regle_b4(Acteur, Parcelle), ID_Regle = regle_b4,
     formater_justification(regle_b4, [Acteur, Parcelle], TraceXAI)).

analyser_speculation_triplet(Acheteur, Vendeur, Parcelle, ID_Regle, TraceXAI) :-
    regle_b1(Acheteur, Vendeur, Parcelle),
    ID_Regle = regle_b1,
    formater_justification(regle_b1, [Acheteur, Vendeur, Parcelle], TraceXAI).

% =====================================================================
% Audit complet de toutes les entités de la base de faits
% =====================================================================
audit_global :-
    write('=== DÉBUT AUDIT GLOBAL LANDGUARD ==='), nl,
    forall(
        acteur(X),
        (
            analyser_entite(X, Regle, Trace) ->
                format("  >> ~w | Règle: ~w | ~w~n", [X, Regle, Trace])
            ;
                format("  OK ~w : aucune anomalie détectée.~n", [X])
        )
    ),
    write('=== FIN AUDIT GLOBAL ==='), nl.
