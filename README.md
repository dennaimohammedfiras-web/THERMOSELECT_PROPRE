# THERMOSELECT — version réorganisée

Application Streamlit de pré-dimensionnement pédagogique de trois systèmes :

1. ECS solaire par capteurs plans ;
2. centrale solaire thermodynamique à capteurs cylindro-paraboliques (CSP) ;
3. pompe à chaleur géothermique avec radiateurs.

## Démarrage sous Windows

1. Extraire entièrement le dossier `THERMOSELECT_PROPRE`.
2. Pour la première installation, connecter le PC à Internet et lancer `PREPARER_AVANT_OFFLINE.bat`.
3. Ensuite, lancer `LANCER_THERMOSELECT.bat`. L'application est disponible à `http://localhost:8501`.
4. Garder le dossier `.venv` après préparation : il contient l'environnement Python nécessaire au fonctionnement hors ligne.

## Tests

Depuis le dossier du projet, exécuter :

```bash
python -m pip install -r requirements.txt
python -m pytest -q
```

## Structure

```text
THERMOSELECT_PROPRE/
├── app.py
├── requirements.txt
├── README.md
├── LANCER_THERMOSELECT.bat
├── PREPARER_AVANT_OFFLINE.bat
├── GUIDE_DEMARRAGE_OFFLINE.txt
├── modules/
│   ├── __init__.py
│   ├── ecs/solar_engine/
│   ├── csp/
│   └── geothermie/
└── tests/test_moteurs.py
```

## État et limites des moteurs

- **ECS :** le moteur transmis est conservé dans `modules/ecs/solar_engine/`.
- **CSP :** les fichiers transmis étaient rangés sous `modules/ecs/csp/`, alors que l'application et les tests les importent depuis `modules/csp/`. Ils ont été déplacés dans `modules/csp/` sans modifier les calculs.
- **Géothermie :** le moteur transmis est conservé dans `modules/geothermie/`.

Les calculs CSP et géothermie sont des modèles pédagogiques simplifiés. Ils ne remplacent pas une étude de conception détaillée, les données constructeur, ni une validation par un ingénieur. Les résultats doivent être interprétés avec les hypothèses et limites documentées dans le code source.

## Sauvegarde

Les anciens fichiers `app.py`, `app(1).py`, `ui_components.py` et les deux anciens README/requirements ne sont pas supprimés de tes fichiers d'origine. Cette version réorganisée est une copie de travail séparée.
