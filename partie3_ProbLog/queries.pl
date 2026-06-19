% =====================================================================
% LandGuard AI - Requêtes d'Inférence ProbLog
% Fichier : queries.pl
% =====================================================================

:- ensure_loaded(probabilistic_rules).

% =====================================================================
% Faits terrain concrets pour les requêtes
% =====================================================================

% Cas 1 : Prête-nom par téléphone (dos_46)
partage_telephone(kofi_46, ama_46).
vend_a(kofi_46, ama_46).
citoyen(kofi_46). citoyen(ama_46).

% Cas 2 : Fraude administrative documentaire (dos_47)
concerne_dossier(dossier_47, parcelle_47).
% document_foncier_altere et temoignage_voisinage_conteste sont probabilistes

% Cas 3 : Notaire suspect + bénéficiaire spéculateur (dos_48)
notaire(maitre_n48).
agent_public(agent_a48).
lien_familial(agent_a48, maitre_n48).
implique_dans(maitre_n48, dossier_48).
citoyen(client_48).
revente_rapide_marquee(client_48).
plus_value_excessive(client_48).
beneficiaire(client_48, dossier_48).

% Cas 4 : Prête-nom IBAN (dos_50)
partage_iban(suspect_a50, suspect_b50).
citoyen(suspect_a50). citoyen(suspect_b50).
beneficiaire(suspect_a50, attr_50). attribution(attr_50).

% Cas 5 : Réseau familial (dos_49)
citoyen(fantome_49). citoyen(tuteur_49).
lien_familial(fantome_49, tuteur_49).
possede_nombreuses_parcelles(fantome_49).
possede(fantome_49, p49_1). possede(tuteur_49, p49_2).
partage_adresse(fantome_49, tuteur_49).
vend_a(fantome_49, tuteur_49).

% =====================================================================
% Requêtes d'inférence
% =====================================================================

% Q1 : Suspicion de prête-nom par téléphone (cas dos_46)
query(suspect_prete_nom(kofi_46, ama_46)).

% Q2 : Suspicion de prête-nom par adresse (cas dos_49)
query(suspect_prete_nom(fantome_49, tuteur_49)).

% Q3 : Fraude administrative sur dossier_47
query(fraude_administrative(dossier_47)).

% Q4 : Fraude systémique composite (dos_48)
query(fraude_systemique_suspecte(client_48, dossier_48)).

% Q5 : Prête-nom IBAN (dos_50)
query(suspect_prete_nom(suspect_a50, suspect_b50)).

% Q6 : Spéculateur confirmé (dos_48)
query(speculateur_confirme(client_48)).

% Q7 : Réseau familial suspect (dos_49)
query(reseau_familial_suspect(fantome_49)).
