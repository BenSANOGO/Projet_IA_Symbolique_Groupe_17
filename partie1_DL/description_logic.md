# Module 1 : Spécifications en Logique de Description (TBox)

## 1. Taxonomie des Concepts (Concepts de Base)
- Citoyen ⊑ Acteur
- AgentPublic ⊑ Acteur
- Promoteur ⊑ Acteur
- Notaire ⊑ Acteur
- ParcelleUrbaine ⊑ Parcelle
- ParcelleRurale ⊑ Parcelle
- Attribution ⊑ Affectation
- Revente ⊑ Affectation
- Héritage ⊑ Affectation
- DossierActif ⊑ Dossier
- DossierSuspect ⊑ Dossier
- Familial ⊑ LienSocial
- Professionnel ⊑ LienSocial
- Financier ⊑ LienSocial

## 2. Définition des Rôles (Relations)
- possede(Acteur, Parcelle)
- traite(AgentPublic, Dossier)
- beneficiaire(Acteur, Affectation)
- concerneDossier(Dossier, Parcelle)
- lienFamilial(Acteur, Acteur)
- vendA(Acteur, Acteur)
- partageTelephone(Acteur, Acteur)
- partageAdresse(Acteur, Acteur)

## 3. Axiomes Complexes (10 requis)
1. **Accaparement Urbain :**
   AccapareurUrbain ≡ Citoyen ⊓ (≥4 possede.ParcelleUrbaine)

2. **Conflit d'Intérêt Direct :**
   ConflitInteretDirect ≡ AgentPublic ⊓ ∃traite.(Dossier ⊓ ∃beneficiaire.Self)

3. **Prête-nom par Téléphone :**
   PreteNomTelephone ≡ Citoyen ⊓ ∃partageTelephone.(Citoyen ⊓ ∃vendA.Citoyen)

4. **Spéculateur Immobilier :**
   Speculateur ≡ Acteur ⊓ (≥3 vendA.Acteur)

5. **Dossier à Haut Risque :**
   DossierHautRisque ≡ Dossier ⊓ ∃concerneDossier.(∃possede⁻¹.AccapareurUrbain)

6. **Réseau de Proximité Familiale :**
   ActeurEnReseauFamilial ≡ Acteur ⊓ ∃lienFamilial.Acteur

7. **Monopole Foncier Rural :**
   AccapareurRural ≡ Acteur ⊓ (≥10 possede.ParcelleRurale)

8. **Transaction Suspecte de Notaire :**
   NotaireComplice ≡ Notaire ⊓ ∃traite.(Dossier ⊓ ∃beneficiaire.(∃lienFamilial.Notaire))

9. **Fraude d'Adresse (Société Écran / Prête-nom) :**
   SuspicionAdressePartagee ≡ Acteur ⊓ ∃partageAdresse.(Promoteur ⊓ ¬Notaire)

10. **Cumul Interdit :**
    AgentCumulard ≡ AgentPublic ⊓ ∃possede.ParcelleUrbaine ⊓ ∃beneficiaire.Attribution

## 4. Contraintes d'Intégrité (CI) (8 requises)
- **CI-1 (Disjonction Parcelle) :** ParcelleUrbaine ⊓ ParcelleRurale ⊑ ⊥
- **CI-2 (Disjonction Rôles Acteurs) :** AgentPublic ⊓ Promoteur ⊑ ⊥
- **CI-3 (Limite Accaparement) :** Citoyen ⊓ (≥4 possede.ParcelleUrbaine) ⊑ DossierSuspect
- **CI-4 (Auto-attribution Interdite) :** AgentPublic ⊓ ∃traite.(Dossier ⊓ ∃beneficiaire.AgentPublic) ⊑ ⊥
- **CI-5 (Même téléphone distincts) :** Acteur ⊓ ∃partageTelephone.¬Self ⊑ SuspicionPreteNom
- **CI-6 (Statut Dossier Éxclusif) :** DossierActif ⊓ DossierSuspect ⊑ ⊥
- **CI-7 (Interdiction d'achat Agent Public) :** AgentPublic ⊓ ∃beneficiaire.Attribution ⊓ ∃traite.Dossier ⊑ ⊥
- **CI-8 (Limitation Héritage) :** ∃beneficiaire.Héritage ⊑ ∃lienFamilial.Acteur