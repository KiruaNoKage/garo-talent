GARO NRP — INCROYABLE TALENT
===========================
Site complet avec serveur Python et base SQLite. Aucun module externe nécessaire.

1. Installer Python 3.10+ si nécessaire (python.org).
2. Extraire le ZIP et ouvrir un terminal dans le dossier garo-talent.
3. Lancer : python server.py (ou py server.py sous Windows).
4. Ouvrir http://localhost:8000.

DATE : avant de lancer, définir EVENT_START avec la date réelle et son fuseau.
Exemple fictif Windows PowerShell :
  $env:EVENT_START="2026-12-20T20:00:00+01:00"
  $env:VOTE_MINUTES="120"
  python server.py
Linux/macOS :
  EVENT_START="2026-12-20T20:00:00+01:00" VOTE_MINUTES=120 python3 server.py
Sans date, le site affiche « date à annoncer » et les inscriptions restent ouvertes.
Les votes ouvrent au lancement et ferment après VOTE_MINUTES (120 par défaut).
Seuls les jurés inscrits peuvent voter, une fois chacun. Le résultat est révélé après la fermeture. En cas d'égalité, un départage hors site est nécessaire. Le prix de 20 000 ryōs est remis en jeu manuellement.

MISE EN LIGNE : héberger le serveur Python (pas seulement les fichiers HTML), sur un hébergement avec disque persistant et HTTPS. Configurer COOKIE_SECURE=1 derrière HTTPS. Le serveur local n'est pas un serveur de production durci : utiliser un proxy HTTPS et des protections contre les abus. Le lecteur Twitch exige un domaine parent valide et HTTPS en production. La chaîne est KiruaNoKage. Le lien Twitch fonctionne même si le lecteur ne s'affiche pas.

LIMITES : aucune administration, aucune messagerie. Les inscriptions sont automatiques. L'identité repose sur un pseudo Discord déclaré et un cookie privé du navigateur, sans vérification Discord : une personne peut contourner la limite d'identité avec un autre pseudo et navigateur. Ne pas effacer les cookies, car il n'y a pas de récupération de compte. Pour un concours public avec enjeu, une authentification Discord réelle est recommandée. Les inscriptions et votes sont enregistrés dans talent.sqlite3, créé au premier démarrage. Sauvegarder ce fichier. Ne pas le publier. Le site ne verse pas les ryōs automatiquement.
