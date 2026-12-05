# Installer et lancer SendToDiscord.bat

Ce guide ajoute `SendToDiscord.bat` au menu **Envoyer vers** de Windows.

## Prérequis

- Windows 10 ou 11
- Le fichier `SendToDiscord.bat`
- Une connexion Internet
- Les éventuels réglages ou programmes demandés par le script (par exemple une URL de webhook Discord)

## Installation

1. Appuie sur **Windows + R**.
2. Tape `shell:sendto`, puis valide avec **Entrée**.
3. Copie `SendToDiscord.bat` dans le dossier qui s'ouvre.

Le chemin complet de ce dossier est `%APPDATA%\Microsoft\Windows\SendTo`.

## Configuration

1. Fais un clic droit sur `SendToDiscord.bat`, puis **Modifier** (sur Windows 11, passe au besoin par **Afficher plus d'options**).
2. Vérifie les réglages à personnaliser, comme l'URL du webhook ou les chemins vers d'autres programmes.
3. Enregistre avec **Ctrl + S**.

Pour créer un webhook : dans Discord, ouvre les **paramètres du salon**, puis **Intégrations > Webhooks > Nouveau webhook > Copier l'URL du webhook**. Il faut avoir la permission de gérer les webhooks.

## Lancement

1. Dans l'Explorateur de fichiers, fais un clic droit sur le fichier à envoyer.
2. Sur Windows 11, clique sur **Afficher plus d'options**.
3. Choisis **Envoyer vers > SendToDiscord.bat**.
4. Attends la fin du script, puis vérifie le salon Discord.

Un double-clic sur le script le lance sans lui transmettre de fichier.

## Dépannage

| Problème | Solution |
|---|---|
| Le script n'apparaît pas dans le menu | Vérifie qu'il est dans `shell:sendto` et que son nom finit par `.bat` (et non `.bat.txt`). |
| La fenêtre se ferme trop vite | Ajoute temporairement `pause` à la fin du script, et avant toute ligne `exit`. |
| Windows bloque le fichier | Si tu connais sa provenance et as vérifié son contenu : clic droit > **Propriétés** > **Débloquer** > **OK**. |
| Rien n'arrive sur Discord | Vérifie l'URL du webhook et la connexion Internet. |
| Un gros fichier est refusé | Il dépasse probablement la limite de taille de Discord. Compresse-le ou raccourcis la vidéo. |

## Sécurité

L'URL d'un webhook permet à quiconque la possède de poster dans le salon. Retire-la avant de partager le script. Si elle a fuité, supprime le webhook et crées-en un nouveau.
