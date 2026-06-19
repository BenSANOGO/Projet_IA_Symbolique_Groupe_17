% =====================================================================
% LandGuard AI - Base de Connaissances Symbolique (TBox)
% Fichier : knowledge_base.pl
% =====================================================================

:- dynamic citoyen/1, agent_public/1, promoteur/1, notaire/1.
:- dynamic parcelle_urbaine/1, parcelle_rurale/1.
:- dynamic possede/2, traite/2, beneficiaire/2, concerne_dossier/2.
:- dynamic lien_familial/2, vend_a/2, partage_telephone/2, partage_adresse/2.
:- dynamic attribution/1, revente/1, heritage/1.
:- dynamic revente_rapide_marquee/1, plus_value_excessive/1, non_mise_en_valeur/1.
:- dynamic acquisition_recente/1, revente_immediate_ordonnee/1.
:- dynamic lien_financier/2, implique_dans/2, partage_iban/2.
:- dynamic possede_nombreuses_parcelles/1.

% ---------------------------------------------------------------------
% 1. Déclaration de la Taxonomie (Hiérarchie des concepts)
% ---------------------------------------------------------------------
acteur(X) :- citoyen(X).
acteur(X) :- agent_public(X).
acteur(X) :- promoteur(X).
acteur(X) :- notaire(X).

parcelle(X) :- parcelle_urbaine(X).
parcelle(X) :- parcelle_rurale(X).

affectation(X) :- attribution(X).
affectation(X) :- revente(X).
affectation(X) :- heritage(X).

dossier_actif(X)   :- dossier(X), \+ dossier_suspect(X).
dossier_suspect(X) :- concerne_dossier(X, _), accaparement_urbain_detecte(X).

lien_social(X,Y) :- lien_familial(X,Y).
lien_social(X,Y) :- lien_financier(X,Y).

% ---------------------------------------------------------------------
% 2. Vérification des Contraintes d'Intégrité (8 CI requises)
% ---------------------------------------------------------------------

% CI-1 : Une parcelle ne peut pas être à la fois Urbaine et Rurale
verifier_ci1(Parcelle) :-
    parcelle_urbaine(Parcelle),
    parcelle_rurale(Parcelle),
    throw(error(violation_ci1(Parcelle), 'CI-1 : Une parcelle ne peut être à la fois urbaine et rurale')).

% CI-2 : Un Agent Public ne peut pas être un Promoteur Privé
verifier_ci2(Acteur) :-
    agent_public(Acteur),
    promoteur(Acteur),
    throw(error(violation_ci2(Acteur), 'CI-2 : Un agent public ne peut pas posséder le statut de promoteur')).

% CI-3 : Maximum 3 parcelles urbaines par citoyen (>=4 => suspect)
verifier_ci3(Citoyen) :-
    citoyen(Citoyen),
    findall(P, (parcelle_urbaine(P), possede(Citoyen, P)), Parcelles),
    length(Parcelles, N), N >= 4,
    throw(error(violation_ci3(Citoyen, N), 'CI-3 : Dépassement du seuil légal de 3 parcelles urbaines')).

% CI-4 : Un agent ne peut pas traiter un dossier dont il est le bénéficiaire direct
verifier_ci4(Agent, Dossier) :-
    agent_public(Agent),
    traite(Agent, Dossier),
    beneficiaire(Agent, Dossier),
    throw(error(violation_ci4(Agent, Dossier), 'CI-4 : Auto-attribution détectée - interdiction de traiter son propre dossier')).

% CI-5 : Même téléphone entre deux acheteurs distincts => suspicion de prête-nom
verifier_ci5(ActeurA, ActeurB) :-
    acteur(ActeurA), acteur(ActeurB),
    ActeurA \= ActeurB,
    partage_telephone(ActeurA, ActeurB),
    vend_a(ActeurA, ActeurB),
    throw(error(violation_ci5(ActeurA, ActeurB), 'CI-5 : Même téléphone entre acheteur/vendeur - suspicion prête-nom')).

% CI-6 : Un dossier ne peut être à la fois Actif et Suspect
verifier_ci6(Dossier) :-
    dossier_actif(Dossier),
    dossier_suspect(Dossier),
    throw(error(violation_ci6(Dossier), 'CI-6 : Statut de dossier exclusif violé - à la fois actif et suspect')).

% CI-7 : Un agent public ne peut pas être bénéficiaire d'une attribution qu'il traite
verifier_ci7(Agent, Dossier) :-
    agent_public(Agent),
    traite(Agent, Dossier),
    beneficiaire(Agent, Attr),
    attribution(Attr),
    concerne_dossier(Dossier, _),
    throw(error(violation_ci7(Agent, Dossier), 'CI-7 : Agent public bénéficiaire direct d''une attribution qu''il instruit')).

% CI-8 : Un héritier doit avoir un lien familial avec le cédant
verifier_ci8(Heritier, Cedant) :-
    heritage(H),
    beneficiaire(Heritier, H),
    \+ lien_familial(Heritier, Cedant),
    throw(error(violation_ci8(Heritier, Cedant), 'CI-8 : Héritage sans lien familial vérifiable avec le cédant')).

% Audit global de toutes les CI
audit_integrite_systeme :-
    (catch(verifier_ci1(_), _, true)),
    (catch(verifier_ci2(_), _, true)),
    (catch(verifier_ci3(_), _, true)),
    (catch(verifier_ci4(_, _), _, true)),
    (catch(verifier_ci5(_, _), _, true)),
    (catch(verifier_ci6(_), _, true)),
    (catch(verifier_ci7(_, _), _, true)),
    (catch(verifier_ci8(_, _), _, true)),
    write('Audit des contraintes d''intégrité terminé.'), nl.

% Prédicat interne utilisé par règles et DL
accaparement_urbain_detecte(X) :-
    findall(P, (parcelle_urbaine(P), possede(X, P)), L),
    length(L, N), N >= 4.
