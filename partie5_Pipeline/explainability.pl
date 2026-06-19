% =====================================================================
% LandGuard AI - Module d'Explicabilité (XAI)
% Fichier : explainability.pl
% =====================================================================

:- ensure_loaded(rules).

% =====================================================================
% Catégorie A — Accaparement
% =====================================================================

formater_justification(regle_a1, [Citoyen], Message) :-
    format(string(Message),
        "ALERTE [A1 - Accaparement Urbain] : Le citoyen (~w) détient au moins 4 parcelles urbaines, dépassant le seuil légal de 3.",
        [Citoyen]).

formater_justification(regle_a2, [Representant], Message) :-
    format(string(Message),
        "ALERTE [A2 - Concentration Familiale] : Le groupe familial centré sur (~w) cumule 8 parcelles ou plus. Suspicion d'accaparement familial coordonné.",
        [Representant]).

formater_justification(regle_a3, [Promoteur], Message) :-
    format(string(Message),
        "ALERTE [A3 - Monopole Rural] : Le promoteur (~w) détient un monopole foncier rural avec au moins 10 parcelles. Violation du plafond réglementaire.",
        [Promoteur]).

formater_justification(regle_a4, [Acteur], Message) :-
    format(string(Message),
        "ALERTE [A4 - Accaparement Mixte] : L'acteur (~w) combine des parcelles urbaines et rurales en quantités anormales (>=2 urbaines ET >=5 rurales).",
        [Acteur]).

% =====================================================================
% Catégorie B — Spéculation
% =====================================================================

formater_justification(regle_b1, [Acheteur, Vendeur, Parcelle], Message) :-
    format(string(Message),
        "ALERTE [B1 - Spéculation Rapide] : Revente ultra-rapide de la parcelle (~w) entre ~w (vendeur) et ~w (acheteur). Profit spéculatif suspecté.",
        [Parcelle, Vendeur, Acheteur]).

formater_justification(regle_b2, [Acteur, Parcelle], Message) :-
    format(string(Message),
        "ALERTE [B2 - Plus-Value Anormale] : L'acteur (~w) réalise une plus-value excessive sur la parcelle (~w) sans mise en valeur du terrain. Spéculation passive.",
        [Acteur, Parcelle]).

formater_justification(regle_b3, [Acteur], Message) :-
    format(string(Message),
        "ALERTE [B3 - Achat Massif Court Terme] : L'acteur (~w) a réalisé 3 acquisitions ou plus dans un délai récent. Comportement spéculatif avéré.",
        [Acteur]).

formater_justification(regle_b4, [Acteur, Parcelle], Message) :-
    format(string(Message),
        "ALERTE [B4 - Attribution-Revente Précipitée] : L'acteur (~w) a bénéficié d'une attribution sur (~w) immédiatement convertie en revente. Opération suspecte.",
        [Acteur, Parcelle]).

% =====================================================================
% Catégorie C — Conflits d'Intérêts
% =====================================================================

formater_justification(regle_c1, [Agent, Beneficiaire, Dossier], Message) :-
    format(string(Message),
        "ALERTE [C1 - Conflit d'Intérêt Familial] : L'agent public (~w) a instruit le dossier (~w) au bénéfice direct d'un membre de sa famille (~w). Favoritisme avéré.",
        [Agent, Dossier, Beneficiaire]).

formater_justification(regle_c2, [Agent, Promoteur], Message) :-
    format(string(Message),
        "ALERTE [C2 - Favoritisme Répétitif] : L'agent public (~w) a instruit 3 dossiers ou plus au bénéfice exclusif du promoteur (~w). Relation de faveur systémique.",
        [Agent, Promoteur]).

formater_justification(regle_c3, [Agent, Acteur, Dossier], Message) :-
    format(string(Message),
        "ALERTE [C3 - Lien Financier Agent/Bénéficiaire] : L'agent public (~w) entretient un lien financier avec le bénéficiaire (~w) du dossier (~w) qu'il instruit.",
        [Agent, Acteur, Dossier]).

formater_justification(regle_c4, [Agent, Notaire, Dossier], Message) :-
    format(string(Message),
        "ALERTE [C4 - Auto-Attribution Indirecte] : L'agent public (~w) a traité le dossier (~w) impliquant un notaire (~w) avec lequel il a un lien familial. Collusion suspectée.",
        [Agent, Notaire, Dossier]).

% =====================================================================
% Catégorie D — Réseaux & Prête-noms
% =====================================================================

formater_justification(regle_d1, [ActeurA, ActeurB], Message) :-
    format(string(Message),
        "ALERTE [D1 - Prête-nom Téléphone] : Suspicion forte de prête-nom. La vente est enregistrée entre ~w et ~w alors qu'ils partagent le même numéro de téléphone.",
        [ActeurA, ActeurB]).

formater_justification(regle_d2, [ActeurA, ActeurB], Message) :-
    format(string(Message),
        "ALERTE [D2 - Réseau Adresse Partagée] : Les acteurs ~w et ~w partagent la même adresse et détiennent un cumul de 5 parcelles ou plus. Société écran suspectée.",
        [ActeurA, ActeurB]).

formater_justification(regle_d3, [A, B, C], Message) :-
    format(string(Message),
        "ALERTE [D3 - Circuit Circulaire / Blanchiment] : Circuit transactionnel fermé détecté (~w → ~w → ~w → ~w). Schéma de blanchiment foncier caractérisé.",
        [A, B, C, A]).

formater_justification(regle_d4, [ActeurA, ActeurB], Message) :-
    format(string(Message),
        "ALERTE [D4 - Prête-nom IBAN] : Les acteurs ~w et ~w partagent le même IBAN et sont tous deux bénéficiaires d'attributions. Fraude financière coordonnée suspectée.",
        [ActeurA, ActeurB]).

% =====================================================================
% Règle composite
% =====================================================================
formater_justification(regle_e1, [Agent, ActeurA, ActeurB, Dossier], Message) :-
    format(string(Message),
        "ALERTE [E1 - Fraude Composite Famille+Réseau] : L'agent (~w) a favorisé un réseau de prête-noms familial (~w / ~w) via le dossier (~w). Fraude multi-critères critique.",
        [Agent, ActeurA, ActeurB, Dossier]).

% Fallback générique pour toute règle non couverte explicitement
formater_justification(ID_Regle, Variables, Message) :-
    format(string(Message),
        "ALERTE [Système - ~w] : Violation détectée. Entités impliquées : ~w.",
        [ID_Regle, Variables]).
