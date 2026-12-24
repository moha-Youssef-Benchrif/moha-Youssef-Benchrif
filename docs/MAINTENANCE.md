# Maintenance du profil

## Comment ça marche

```
API GitHub ──> github_api.py ──> metrics.py ──> generators/*.py ──> assets/*.svg
                (collecte)        (calculs)       (rendu)            README (bloc texte)
```

| Fichier | Rôle |
|---|---|
| `scripts/config.py` | Couleurs, tailles, textes FR/EN, projets, technologies. **Le seul à modifier en temps normal.** |
| `scripts/github_api.py` | Collecte des données publiques. |
| `scripts/metrics.py` | Définitions des indicateurs. |
| `scripts/svg.py` | Briques communes : texte mesuré, fenêtre terminal, icônes. |
| `scripts/generators/` | Un module par panneau, plus les deux README. |
| `scripts/main.py` | Orchestration, validation, écriture. |
| `assets/data.json` | Dernier instantané des données (public). |
| `.github/workflows/update-profile.yml` | Mise à jour quotidienne. |

## Commandes

```powershell
python -m unittest discover -s tests
```

```powershell
python scripts/main.py
```

Sans `GITHUB_TOKEN`, la collecte passe par la CLI `gh` déjà connectée.

| Option | Effet |
|---|---|
| `--from-cache` | Régénère à partir de `assets/data.json`, sans réseau. |
| `--readme` | Réécrit `README.md` et `README.fr.md` depuis les modèles. |
| `--force` | Réécrit même si les chiffres n'ont pas changé. |

## Modifier le contenu

- **Texte du README** : modifiez `scripts/generators/readme.py`, puis lancez `python scripts/main.py --from-cache --readme`.
  Une retouche faite directement dans `README.md` est conservée par la mise à jour quotidienne (seul le bloc entre
  `<!-- data:start -->` et `<!-- data:end -->` change), mais `--readme` l'écrase.
- **Taille des images** : les panneaux gardent leur taille propre (846 ou 360) et sont centrés. N'ajoutez pas
  `width="100%"` : la version étroite serait agrandie sur tablette.
- **Ajouter un projet phare** : une entrée dans `PROJECTS` (`config.py`), puis `--from-cache --readme`.
- **Technologies** : `TECH` pour ce qui est visible dans un dépôt public, `TECH_ALSO` pour le reste. Déplacez une
  technologie de la seconde liste vers la première quand un dépôt la montre.
- **Couleurs et tailles** : haut de `config.py`. Les tests refusent un texte sous 15 px ou un contraste insuffisant.

## Portrait ASCII

`assets/ascii-avatar.txt` est tiré de l'avatar actuel. Pour utiliser une photo (demande Pillow) :

```powershell
python scripts/make_ascii_avatar.py photo.jpg 72 46 x0,y0,x1,y1 --oval
```

`x0,y0,x1,y1` est le cadrage du visage en pixels ; gardez `colonnes ≈ 2 × lignes × largeur / hauteur`.
Puis `python scripts/main.py --from-cache`. Ne versionnez pas la photo si vous ne voulez pas la publier.

## Définitions des indicateurs

| Indicateur | Définition |
|---|---|
| 12 derniers mois | 12 mois civils, mois courant inclus. La heatmap, les barres et le total couvrent la même période. |
| Contributions | Total du calendrier GitHub : commits, pull requests, issues, revues et dépôts créés. |
| Contributions totales | Depuis le premier jour actif du compte. |
| 30 derniers jours | Les 30 derniers jours, aujourd'hui compris ; écart avec les 30 précédents en valeur absolue. |
| Série en cours | Jours consécutifs actifs. Un « aujourd'hui » encore vide ne la rompt pas. |
| Moyenne par jour actif | Total de la période divisé par le nombre de jours actifs. |
| Langages | Octets de code des dépôts publics, hors forks, hors ce dépôt, hors fichiers générés et tiers ; notebooks : cellules de code seulement. Ce n'est pas un niveau de maîtrise. |
| Étoiles | Dépôts publics, hors forks. |
| PR et issues | Publiques, depuis l'origine. |

Les dates sont celles que renvoie le calendrier GitHub ; la date du jour est prise en UTC.

## Mise à jour automatique

- Chaque jour à 03:17 UTC, à la demande (**Actions → Update profile → Run workflow**), et après une modification de
  `scripts/` ou `tests/`.
- Jeton : le `GITHUB_TOKEN` éphémère du workflow. Aucun secret à créer. Il ne voit que les données publiques ; si vous
  activez « Private contributions » sur votre profil, les totaux de GitHub peuvent inclure des contributions privées,
  affichées alors comme « autres ».
- En cas d'erreur (API, limite de débit, texte qui déborde), le job échoue et **le dernier rendu reste en place**.
- GitHub suspend les workflows planifiés d'un dépôt resté 60 jours sans activité : un clic sur **Enable** les relance.

## Dépannage

| Symptôme | Cause probable | Action |
|---|---|---|
| `LayoutError: « … » ne tient pas` | Texte trop long dans `config.py` | Raccourcir le texte indiqué. |
| `HTTP 403/429` | Limite de débit | Relancer plus tard. |
| `plus de 100 dépôts` | Pagination non gérée | Ajouter la pagination dans `github_api.py`. |
| Images anciennes sur GitHub | Cache d'images | Attendre quelques minutes, puis recharger. |
