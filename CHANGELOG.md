# Journal des modifications

## 4.0.1

- Correction de l'erreur HTTP 422 lors de la connexion avec les comptes internes en `.local`.
- Normalisation automatique de l'adresse électronique (espaces et majuscules).
- Suppression de la dépendance `email-validator`, inutile pour les comptes Active Directory internes.
- Ajout de tests de non-régression pour les adresses internes et les adresses mal formées.
