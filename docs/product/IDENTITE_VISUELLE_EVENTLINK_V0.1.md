# Identité visuelle des images EventLink — v0.1

**Statut : décisions utilisateur intégrées, détails graphiques à spécifier.**  
**Date : 27 décembre 2026**

## 1. Intention

L'image générée doit représenter clairement l'événement ou l'opportunité décrite par sa fiche EventLink. Elle sert d'illustration de contenu, pas d'affiche publicitaire inventant des informations, ni de simple fond décoratif.

La scène doit être compréhensible au premier regard et refléter l'activité, le domaine ou le contexte de l'opportunité.

## 2. Rendu visuel

Aucun style artistique unique n'est imposé à ce stade. Le choix entre rendu photographique, illustration réaliste ou autre traitement doit être guidé par la capacité à représenter le contenu fidèlement.

Principes :
- privilégier une scène lisible et cohérente avec le sujet ;
- éviter les effets graphiques qui prennent le dessus sur l'événement ;
- ne pas fabriquer une photographie documentaire d'un événement réel qui n'a pas été fourni comme référence ;
- distinguer une illustration représentative d'une image documentaire authentique ;
- ne pas inventer de logos d'organisations, de dates, de lieux ou de personnes identifiables.

## 3. Format

- **Format validé : paysage 16:9.**
- La résolution de production sera décidée après les premiers essais et selon les contraintes du modèle et de l'affichage EventLink.
- Le cadrage doit laisser une zone sûre pour le logo dans un coin inférieur.

## 4. Logo EventLink

- **Décision validée :** afficher le logo officiel d'EventLink dans un coin inférieur de l'image.
- Ne pas demander au modèle génératif de créer ou reproduire le logo.
- Ajouter le logo après génération, par un composant de composition d'image déterministe.
- La position exacte, la taille, l'opacité, les marges et le traitement du contraste restent à définir.
- Utiliser uniquement l'actif officiel fourni par le projet, jamais une approximation inventée par le modèle.

## 5. Cohérence de marque

La palette actuelle du thème EventLink dans `lib/config/theme.dart` comprend notamment :
- orange principal `#FF6B1A` ;
- orange foncé `#E85A0C` ;
- orange clair `#FFB088` ;
- fond orangé très clair `#FFF1E8` ;
- accents de catégories : bleu formation, vert opportunité, violet hackathon, ambre bourse et turquoise ressource.

Ces couleurs servent de repères de marque pour le système de prompts et les éventuels éléments graphiques. Elles ne doivent pas être forcées dans toutes les scènes : les couleurs naturelles du sujet doivent rester crédibles.

## 6. Chaîne de production de l'image

1. Générer la scène représentant l'opportunité à partir du brief structuré.
2. Vérifier que le cadrage est en 16:9 et que la scène reste lisible.
3. Préparer un espace sûr dans un coin inférieur.
4. Ajouter l'actif officiel du logo EventLink par composition.
5. Exporter l'image finale et conserver la version sans logo pour faciliter les rééditions et les évaluations du générateur.

## 8. Implémentation technique du compositing — 30 décembre 2026

Le composant `scripts/pipeline/composite_eventlink_logo.py` ajoute un actif fourni explicitement dans un coin inférieur d'un rendu approuvé. Il conserve le PNG brut, écrit un PNG final distinct et trace les empreintes SHA-256 du rendu et du logo. L'image finale marquée devient la cible de la revue humaine lorsqu'elle existe.

Les valeurs techniques initiales sont configurables : coin inférieur droit par défaut, largeur maximale 16 %, hauteur maximale 14 %, marge 3,5 % du petit côté. Elles ne remplacent pas une validation graphique. Aucun fond de contraste automatique n'est ajouté. Le dépôt Text2Image ne contient pas encore l'actif officiel ; l'icône d'application EventLink ne sera pas assimilée au logo de contenu sans confirmation.

## 7. Points ouverts

- Rendu par défaut : photographique réaliste ou illustration réaliste ?
- Coin exact pour le logo : bas gauche ou bas droite ?
- Taille, marge et fond du logo pour rester lisible sur les scènes claires ou sombres.
- Résolution exacte à produire.
