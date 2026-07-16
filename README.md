# SPSTN GED conversationnelle v4

Application monolithique professionnelle de pilote, compatible Python 3.14 sous Windows. L'interface est servie par FastAPI : Node.js, npm et Vite ne sont pas nécessaires.

## Installation
1. Décompresser l'archive dans un dossier local non synchronisé, par exemple `C:\SPSTN\ged-v4`.
2. Lancer `scripts\INSTALLER_WINDOWS_PY314.bat`.
3. Lancer `scripts\DEMARRER_WINDOWS.bat`.
4. Ouvrir `http://127.0.0.1:8765`.

## Comptes temporaires
- `admin@spstn.local` / `Admin123!`
- `manager@spstn.local` / `Manager123!`
- `personnel@spstn.local` / `Personnel123!`

## Formats
PDF texte et PDF scanné (OCR si Tesseract est installé), DOCX, XLSX, PPTX, ODT, ODS, ODP, images et formats texte.

## Tesseract
Installer Tesseract avec les langues `fra` et `eng`, puis renseigner `SPSTN_TESSERACT_CMD` dans `.env` ou comme variable système.

## Production
Pour la production, définir une clé secrète forte, PostgreSQL via `SPSTN_DATABASE_URL`, HTTPS, antivirus à l'import, sauvegardes, supervision et Active Directory.


## Correction v4.0.1

La validation de connexion accepte désormais les adresses internes telles que `admin@spstn.local`. La dépendance `email-validator` n’est plus requise.
