# Audit complémentaire du corpus visuel Text2Image v0.2

Date : 28 décembre 2026  
Statut : audit complémentaire exploratoire ; l'archive et les données v0.2 originales ne sont pas modifiées.

## 1. Périmètre et méthode

Inspection des 20 fiches sources et des 40 paires supervisées contenues dans :

- `data/training/text2image_visual_planner_pilot_v0.2.zip`
- `opportunities_pilot_v0.1.json`
- `visual_planning_pairs_pilot_v0.2.json`

L'analyse compare les champs `visual_brief` aux descriptions et notes de leurs fiches sources, puis vérifie la cohérence interne des variantes. Il s'agit d'un audit éditorial du contenu disponible, et non d'une nouvelle vérification auprès des organisateurs.

## 2. Défauts prioritaires confirmés

| Exemples | Défaut | Correction nécessaire |
|---|---|---|
| TI-OPP-001-V1 | Le prompt suggère un formulaire papier structuré alors que la fiche décrit une candidature en ligne sur le portail officiel. | Remplacer le formulaire par une consultation de portail sur ordinateur ; garder les éventuels papiers comme accessoires neutres seulement s'ils ne suggèrent pas un formulaire officiel. |
| TI-OPP-005-V1/V2 | Les cibles décrivent une équipe qui conçoit/teste un prototype logiciel ou un prototype d'IA. La fiche dit que les jeunes proposent une solution d'IA pour un défi africain ; elle ne confirme pas un prototype ni une phase de développement/test. | Représenter une équipe qui réfléchit, formule ou présente une proposition. Un ordinateur et des formes abstraites de données peuvent rester des choix illustratifs, sans prototype explicite. Ne pas imposer un secteur. |
| TI-OPP-016-V2 | La scène montre des échanges en petits groupes dans un foyer pendant une pause, mais les acteurs et les éléments obligatoires reprennent ceux de la variante auditorium (intervenant sur scène, écran, auditorium). | Harmoniser acteurs, objets, action et éléments obligatoires avec la scène de foyer ; ou modifier la scène pour correspondre à l'auditorium. |
| TI-OPP-020-V1/V2 | Les objets mentionnent « prototype ou produit technologique », alors que la fiche exige des produits commercialisés sur au moins un marché africain et une traction commerciale démontrable. | Employer exclusivement « produit technologique commercialisé » ou « produit existant », sans prototype. |
| TI-OPP-020-V1/V2 | La scène de pitch devant des investisseurs n'explicite pas que seuls les six finalistes sont invités à pitcher à Paris. | Soit illustrer un produit en démonstration sans jury, soit cadrer explicitement la scène comme une représentation éditoriale du pitch réservé aux six finalistes. Ne pas présenter toutes les candidatures comme finalistes. |

## 3. Points à revoir lors de la révision complète

- TI-OPP-013-V2 : la scène de démonstration n'est pas entièrement reflétée par les acteurs/objets hérités de la variante atelier de discussion.
- TI-OPP-015-V1/V2 : les cibles parlent d'un produit à présenter, mais conservent « prototype logiciel » dans la liste des objets. Vérifier le statut réellement décrit dans la fiche et éviter de remplacer un produit par un prototype.
- TI-OPP-018-V1/V2 : une technologie d'assistance est bien le sujet de l'appel, mais la forme de l'appareil n'est pas connue. La représentation doit rester abstraite/générique et ne pas suggérer un dispositif spécifique comme fait confirmé.
- TI-OPP-008-V1/V2 : le secteur spatial et les données satellitaires sont mentionnés ; une maquette de satellite ne doit pas être comprise comme le matériel effectivement utilisé par le programme de stage. Préférer un indice spatial abstrait si la distinction est ambiguë.

## 4. Cohérence du style visuel

Les 40 cibles contiennent 24 libellés distincts pour `visual_style`. Les formulations alternent photographie documentaire/événementielle/technologique et illustrations éditoriales 2D ou 3D. Cette hétérogénéité peut rendre l'apprentissage d'une identité visuelle constante difficile avec seulement 40 exemples.

Pour la prochaine version, définir un vocabulaire contrôlé et documenté. Si l'identité souhaitée est l'illustration 3D éditoriale semi-réaliste, l'utiliser de façon cohérente dans les exemples d'entraînement, puis réserver les changements de style à une variable explicitement contrôlée et évaluée.

## 5. Limites du protocole d'évaluation actuel

- Les 40 exemples sont des cibles synthétiques construites à partir de 20 fiches, pas 40 observations indépendantes.
- Le test initial contient quatre exemples issus de seulement deux fiches sources : TI-OPP-005 et TI-OPP-020.
- Ces deux fiches ont maintenant servi à plusieurs comparaisons de prompts. Elles doivent être considérées comme un jeu de développement, et non plus comme un test final indépendant.
- La conformité JSON et la fidélité factuelle sont deux critères séparés. Une sortie conforme au schéma peut rester factuellement fausse.
- La perte de validation ne démontre ni l'exactitude factuelle, ni la qualité visuelle, ni la généralisation.

## 6. Décisions recommandées avant tout nouvel entraînement

1. Conserver l'adaptateur v0.2 et l'archive d'entraînement intactes.
2. Corriger les cinq défauts prioritaires et passer en revue les points de la section 3.
3. Réduire le nombre de styles à un vocabulaire contrôlé cohérent avec l'identité visuelle cible.
4. Auditer et faire relire les 40 cibles avant de les déclarer utilisables pour un nouvel entraînement.
5. Constituer un nouveau jeu de test indépendant à partir de fiches sources qui n'ont servi ni à l'entraînement ni au développement des prompts.
6. Comparer d'abord le prompt original v0.2 avec des variantes progressives, en changeant une dimension à la fois.

## 7. Conclusion

Le corpus v0.2 reste utile comme pilote technique, mais il n'est pas suffisamment propre ni assez diversifié pour justifier immédiatement un nouvel entraînement. Les défauts factuels identifiés doivent être corrigés avant toute version d'adaptateur destinée à des essais plus larges.

Le prompt système original v0.2 est conservé comme référence de génération, car le test comparatif actuel a produit quatre sorties respectant le schéma complet. Ce résultat ne valide pas leur fidélité factuelle.
