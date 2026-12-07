# Diagrammes du TP final

Chaque diagramme est fourni en SVG, pour une lecture vectorielle, et en PNG,
pour l'insertion dans un document. Les chronogrammes utilisent des temps
illustratifs, pas des mesures experimentales.

| Fichier | Contenu |
| --- | --- |
| 01_architecture | Composants et circulation des evenements |
| 02_classes | Classes reelles et module app.py |
| 03_etats_creation | Etats de creation |
| 04_etats_deplacer_supprimer | Etats de deplacement et suppression |
| 05_chrono_creation | Creation multimodale |
| 06_chrono_deplacement | Selection puis destination |
| 07_chrono_suppression | Parole puis selection |
| 08_chrono_timeout | Creation par expiration du delai |
| 09_sequence_creation | Sequence entre cinq participants |

Les fichiers DOT sont les sources Graphviz des quatre premiers diagrammes.
Exemple de regeneration : `dot -Tsvg 02_classes.dot -o 02_classes.svg`.
Les autres schemas sont directement editables en SVG.

La machine est une machine a etats ETENDUE : son contexte (action, forme,
couleur, cible, position, horodatage) participe aux gardes. Les figures
presentent les parcours compatibles ; la section 7 du rapport decrit les
priorites, le timeout et les changements d'action.
