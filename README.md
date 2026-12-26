# R4iMax unlocked : firmware V4.5 sans date d'expiration

> **English summary.** The R4iMax flashcart (`www.r4imax.com`, site now offline) ships a kernel that refuses to work after 2 September 2019 ("Wrong date or firmware expired"). This repository contains the V4.5 kernel with both date checks removed and both anti-tamper checksums fixed, plus a script that rebuilds it from the original `R4.dat`. Tested on a 3DS XL on 26 December 2026. No games or saves included.

La R4iMax est une carte pour Nintendo DS/3DS dont le site officiel n'existe plus. Son dernier firmware, la V4.5, cesse de fonctionner après le **2 septembre 2019**, et aucune mise à jour n'est disponible. Ce dépôt fournit ce firmware corrigé, qui fonctionne à la date du jour.

## Est-ce la bonne carte ?

Ce firmware est prévu pour la carte dont l'étiquette indique **« R4 MAX / Revolution for DS / www.r4imax.com »**. Elle utilise un noyau de type DSTTi « DEMON » et démarre sur un fichier nommé `R4.dat`.

Beaucoup de cartes R4 se ressemblent sans être compatibles. Le firmware **Ace3DS+** (`_ds_menu.dat`), par exemple, ne convient pas à celle-ci : il affiche « ? MENU » ou « No SD Card ».

## Installation

1. Sauvegarder le contenu de la carte SD.
2. Vider la carte SD. Sur Mac, supprimer aussi ses fichiers de la Corbeille, sinon ils occupent toujours la place.
3. Copier le **contenu** du dossier [`SD/`](SD) à la racine de la carte.
4. Créer un dossier `Games` et y placer ses propres jeux `.nds`, avec leur sauvegarde `.sav` du même nom.
5. Laisser la console à la date du jour et lancer la carte.

**Format de la carte :** FAT32 avec des blocs de **32 Ko**. Éviter le formatage par l'Utilitaire de disque du Mac : sur une carte de 4 Go, il crée des blocs de 4 Ko, et le firmware ne démarrait plus dans l'émulateur.

**Jeu sans sauvegarde :** dans l'émulateur, un jeu sans fichier `.sav` se bloque au lancement, y compris avec le firmware d'origine. Ce point n'a pas été vérifié sur la console. En cas de blocage, créer une sauvegarde vide de 512 Ko :

```bash
head -c 524288 /dev/zero > "Nom du jeu.sav"
```

## Ce qui a été modifié

Quatre endroits de `R4.dat`, soit 10 octets différents. Le reste du fichier est identique à l'original.

| Position dans le fichier | Adresse en mémoire | Avant | Après | Rôle |
|---|---|---|---|---|
| `0x065CC` | `0x020063CC` | `13 00 00 9A` | `13 00 00 EA` | Date, contrôle 1 : la liste des jeux n'est plus vidée |
| `0x1EE64` | `0x0201EC64` | `F2 04 00 8A` | `00 00 A0 E1` | Date, contrôle 2 : le message rouge ne s'affiche plus |
| `0x495F4` | `0x020493F4` | `61 F5` | `5E FC` | Somme de contrôle du programme (codée) |
| `0x495FA` | `0x020493FA` | `66 50 1E` | `B0 72 B5` | Somme de contrôle de la table elle-même |

| Fichier | SHA-256 |
|---|---|
| `R4.dat` V4.5 d'origine | `5ef7990fe0a750648482e49ea75b13d462bae7d8141a90899a106de34da977c5` |
| `R4.dat` corrigé | `f1f701abaf77e0e088e2d9c5da2a8de68853c918848157706f83fe49a3ef0454` |

### Recréer le fichier soi-même

Le script vérifie l'original, applique les quatre modifications, puis contrôle le résultat :

```bash
python3 outils/corriger_R4dat.py R4.dat R4_corrige.dat
```

Pour vérifier les fichiers du dépôt :

```bash
shasum -a 256 -c SHA256SUMS
```

## Comment la solution a été trouvée

L'analyse a combiné le désassemblage du code ARM9 et ARM7, puis un petit émulateur DS écrit pour l'occasion, qui exécute le firmware avec une image de carte SD.

| Version | Modification ajoutée | Résultat sur la console |
|---|---|---|
| v1 | contrôle de date 1 | message rouge d'expiration |
| v2 | contrôle de date 2 | blocage sur « Loading » |
| v3 | somme de contrôle du programme | blocage sur « Loading » |
| **v4** | somme de contrôle de la table | **menu, liste des jeux et lancement d'un jeu** |

### Les deux protections anti-modification

1. **Somme du programme.** Au démarrage, le processeur ARM7 calcule un CRC16 du programme ARM9. Le résultat est comparé à une valeur codée dans une table située en `0x020493F0`. S'il diffère, la mémoire est effacée ou le programme entre dans une boucle sans fin. La valeur attendue passe de `0x665D` à `0xE1BF`.
2. **Somme de la table.** La table contient aussi, à la position +10, une somme de 3 octets calculée sur ses propres valeurs. Elle est vérifiée en `0x0201D600`. La v3 modifiait la table sans mettre à jour cette somme, d'où le blocage. Elle passe de `0x1E5066` à `0xB572B0`.

Toute nouvelle modification du programme oblige donc à recalculer la première somme, **puis** la seconde.

### L'erreur `disk errcode=-81`

Après le déblocage, un jeu refusait encore de se lancer avec ce message. La date n'était pas en cause : le chargeur n'accepte que les jeux coupés en **16 morceaux au maximum** sur la carte. La corbeille de la SD occupait près de 2 Go et l'espace restant était très fragmenté. Vider entièrement la carte, puis tout recopier, a réglé le problème.

## Dépannage

| À l'écran | Cause | Solution |
|---|---|---|
| Message rouge sur la date | `R4.dat` d'origine | Utiliser celui de ce dépôt |
| Bloqué sur « Loading » | `R4.dat` modifié sans corriger les deux sommes | Utiliser celui de ce dépôt |
| `disk errcode=-81` | Jeu trop morcelé sur la carte SD | Vider la carte, corbeille comprise, puis recopier |
| « ? MENU » ou « No SD Card » | Firmware Ace3DS+ | Installer ce firmware |

## Ce qui a été testé

**Sur une vraie console** (3DS XL, 26 décembre 2026) :
- démarrage à la date du jour, menu et liste des jeux ;
- lancement d'un jeu et lecture de sa sauvegarde.

**Dans l'émulateur seulement :** démarrage aux dates de 2027 et 2035. L'émulateur suppose que la carte répond correctement et s'arrête au moment où le jeu prend la main.

**Pas encore confirmé :**
- l'enregistrement d'une nouvelle progression ;
- les autres jeux et les autres modèles de console ;
- le dossier `SD/` exactement tel qu'il est publié. Son `R4.dat` est celui testé sur la console, mais `DEMON0.SYS` a été remplacé par un fichier vide de même taille, `R4I.SAV` et `DEMON.SYS` ont été retirés, et le lecteur Moonshell n'est pas inclus.

## Ce qui n'est pas dans le dépôt

- **Aucun jeu ni aucune sauvegarde.**
- `DEMON0.SYS` d'origine : la carte y laisse des morceaux du dernier jeu lancé.
- `SWRESET.SYS`, `DEMON.SYS` et `R4I.SAV` : ils gardent la trace des jeux utilisés.
- `up3dsv30.nds` et `up3dsv62.nds` : ils semblent mettre à jour la carte elle-même. Ils n'ont jamais été lancés, et il est déconseillé de le faire sans savoir ce qu'ils font.

## Licence et avertissement

| Contenu | Droits |
|---|---|
| `outils/`, `README.md` | [Licence MIT](LICENSE) : réutilisation libre en conservant la mention de l'auteur |
| `SD/` (firmware, même corrigé, menu, thèmes, police, base de codes) | Propriété de leurs auteurs respectifs, **aucune licence accordée** |

Les fichiers de `SD/` sont fournis pour que les cartes déjà achetées continuent de fonctionner après la disparition de l'éditeur. Un ayant droit peut demander leur retrait en ouvrant un [ticket](https://github.com/realdev-fr/r4imax-unlocked/issues).

Projet indépendant, sans lien avec R4iMax ni Nintendo. À utiliser à ses propres risques, avec des jeux que l'on possède. Analyse réalisée avec l'aide de Claude Code.
