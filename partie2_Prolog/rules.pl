% =====================================================================
% LandGuard AI - Règles Logiques (Moteur d'Inférence Prolog)
% Fichier : rule.pl
% =====================================================================

:- ensure_loaded(knowledge_base).

% =====================================================================
% CATÉGORIE A : Accaparement & Concentration Immobilière (4 règles)
% =====================================================================

% Règle A1 : Accaparement Urbain Individuel (>= 4 parcelles urbaines)
regle_a1(Citoyen) :-
    citoyen(Citoyen),
    findall(P, (parcelle_urbaine(P), possede(Citoyen, P)), Parcelles),
    length(Parcelles, N),
    N >= 4.

% Règle A2 : Concentration Familiale Élargie (>= 8 parcelles cumulées famille)
regle_a2(FamilleRepresentant) :-
    citoyen(FamilleRepresentant),
    findall(P, (parcelle(P),
        (possede(FamilleRepresentant, P) ;
         (lien_familial(FamilleRepresentant, Membre), possede(Membre, P)))),
        Parcelles),
    sort(Parcelles, UniqueParcelles),
    length(UniqueParcelles, N),
    N >= 8.

% Règle A3 : Monopole Foncier Rural par un Promoteur (>= 10 parcelles rurales)
regle_a3(Promoteur) :-
    promoteur(Promoteur),
    findall(P, (parcelle_rurale(P), possede(Promoteur, P)), Parcelles),
    length(Parcelles, N),
    N >= 10.

% Règle A4 : Accaparement Mixte (>= 2 urbaines ET >= 5 rurales)
regle_a4(Acteur) :-
    acteur(Acteur),
    findall(Pu, (parcelle_urbaine(Pu), possede(Acteur, Pu)), L1), length(L1, Nu),
    findall(Pr, (parcelle_rurale(Pr), possede(Acteur, Pr)), L2), length(L2, Nr),
    Nu >= 2, Nr >= 5.


% =====================================================================
% CATÉGORIE B : Spéculation & Flux Financiers Anormaux (4 règles)
% =====================================================================

% Règle B1 : Revente Ultra-Rapide (spéculation à la volée)
regle_b1(Acheteur, Vendeur, Parcelle) :-
    vend_a(Vendeur, Acheteur),
    possede(Acheteur, Parcelle),
    revente_rapide_marquee(Parcelle).

% Règle B2 : Plus-Value Anormale sans mise en valeur
regle_b2(Acteur, Parcelle) :-
    possede(Acteur, Parcelle),
    plus_value_excessive(Parcelle),
    non_mise_en_valeur(Parcelle).

% Règle B3 : Achat Spéculatif Massif à Court Terme (>= 3 acquisitions récentes)
regle_b3(Acteur) :-
    acteur(Acteur),
    findall(P, (possede(Acteur, P), acquisition_recente(P)), L),
    length(L, N),
    N >= 3.

% Règle B4 : Attribution immédiatement suivie d'une revente ordonnée
regle_b4(Acteur, Parcelle) :-
    beneficiaire(Acteur, Affectation),
    attribution(Affectation),
    concerne_dossier(Dossier, Parcelle),
    revente_immediate_ordonnee(Dossier).


% =====================================================================
% CATÉGORIE C : Conflits d'Intérêts & Abus de Pouvoir (4 règles)
% =====================================================================

% Règle C1 : Traitement de Dossier d'un Membre de la Famille (Favoritisme)
regle_c1(Agent, Beneficiaire, Dossier) :-
    agent_public(Agent),
    traite(Agent, Dossier),
    beneficiaire(Beneficiaire, Dossier),
    lien_familial(Agent, Beneficiaire).

% Règle C2 : Favoritisme Répétitif envers un Promoteur Privé (>= 3 dossiers)
regle_c2(Agent, Promoteur) :-
    agent_public(Agent),
    promoteur(Promoteur),
    findall(D, (traite(Agent, D), beneficiaire(Promoteur, D)), Dossiers),
    length(Dossiers, N),
    N >= 3.

% Règle C3 : Traitement de Dossier à Proximité Financière
regle_c3(Agent, Acteur, Dossier) :-
    agent_public(Agent),
    traite(Agent, Dossier),
    beneficiaire(Acteur, Dossier),
    lien_financier(Agent, Acteur).

% Règle C4 : Auto-Attribution Indirecte via un Notaire Lié
regle_c4(Agent, Notaire, Dossier) :-
    agent_public(Agent),
    traite(Agent, Dossier),
    notaire(Notaire),
    implique_dans(Notaire, Dossier),
    lien_familial(Agent, Notaire).


% =====================================================================
% CATÉGORIE D : Réseaux d'Influence & Prête-noms (4 règles)
% =====================================================================

% Règle D1 : Prête-nom suspect par partage de Téléphone + vente entre eux
regle_d1(ActeurA, ActeurB) :-
    acteur(ActeurA), acteur(ActeurB),
    ActeurA \= ActeurB,
    partage_telephone(ActeurA, ActeurB),
    vend_a(ActeurA, ActeurB).

% Règle D2 : Réseau d'Adresse Partagée avec concentration foncière (>= 5 parcelles cumulées)
regle_d2(ActeurA, ActeurB) :-
    acteur(ActeurA), acteur(ActeurB),
    ActeurA \= ActeurB,
    partage_adresse(ActeurA, ActeurB),
    findall(P, (possede(ActeurA, P) ; possede(ActeurB, P)), TotalParcelles),
    sort(TotalParcelles, Uniques),
    length(Uniques, N),
    N >= 5.

% Règle D3 : Structure Transactionnelle Circulaire — Blanchiment foncier (A→B→C→A)
regle_d3(A, B, C) :-
    vend_a(A, B),
    vend_a(B, C),
    vend_a(C, A),
    A \= B, B \= C, A \= C.

% Règle D4 : Prête-nom via IBAN partagé entre bénéficiaires d'attributions
regle_d4(ActeurA, ActeurB) :-
    acteur(ActeurA), acteur(ActeurB),
    ActeurA \= ActeurB,
    partage_iban(ActeurA, ActeurB),
    beneficiaire(ActeurA, Aff),
    attribution(Aff).


% =====================================================================
% RÈGLE COMPOSITE (Bonus) : Fraude multi-critères (synthèse D+C)
% =====================================================================
% Règle E1 : Réseau familial de prête-noms avec adresse masquée ET conflit d'intérêt
regle_e1(Agent, ActeurA, ActeurB, Dossier) :-
    regle_d2(ActeurA, ActeurB),
    lien_familial(Agent, ActeurA),
    regle_c1(Agent, ActeurA, Dossier).
