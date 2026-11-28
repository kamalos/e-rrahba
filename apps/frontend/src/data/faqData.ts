export interface FAQItem { question: string; answer: string }

export const FAQ_ITEMS: FAQItem[] = [
  {
    question: "Quel est l'objectif de cette application ?",
    answer:
      "E-RRAHBA est un projet universitaire de Machine Learning. Elle aide à estimer le prix d'un mouton au Maroc avant l'Aïd al-Adha 2027, afin de savoir à quoi s'attendre avant d'acheter.",
  },
  {
    question: 'Comment fonctionne la prédiction du prix ?',
    answer:
      "Vous renseignez les caractéristiques de l'animal (poids, âge, race, sexe) et le contexte du marché (région, jours avant l'Aïd, demande, pluviométrie, offre, pouvoir d'achat). Ces informations sont envoyées au serveur, où un modèle de régression polynomiale entraîné calcule le prix en dirhams.",
  },
  {
    question: 'Quels facteurs influencent le prix des moutons au Maroc ?',
    answer:
      "Principalement le poids, l'âge, la race et le sexe de l'animal, puis la proximité de l'Aïd, la demande, l'offre de bétail, la pluviométrie (qui agit sur les pâturages) et le pouvoir d'achat des ménages. La région joue aussi un rôle.",
  },
  {
    question: "Qu'est-ce que la régression polynomiale ?",
    answer:
      "C'est une extension de la régression linéaire qui ajoute des puissances des variables (x², x³…). Elle permet de modéliser des relations courbes, par exemple un prix qui n'augmente pas au même rythme à chaque kilo de poids.",
  },
  {
    question: 'Les prédictions affichées sont-elles réelles ?',
    answer:
      "Ce sont des estimations calculées par le modèle de régression polynomiale entraîné pour ce projet. Le jeu de données a été nettoyé et calibré avec des règles de prix du marché marocain : une partie des valeurs est donc ajustée, et ces estimations ne sont pas des prix officiels ni garantis.",
  },
  {
    question: 'Quelles races de moutons sont prises en charge ?',
    answer:
      "Le formulaire ne propose que les races présentes dans le jeu de données d'entraînement : Sardi, Timahdite, Beni Guil, D'man et Boujaad. Les noms associés aux codes du jeu de données sont une convention du projet, donc les écarts de prix entre races sont indicatifs.",
  },
  {
    question: 'Puis-je prédire les prix pour différentes régions du Maroc ?',
    answer:
      "Oui, parmi les régions présentes dans le jeu de données d'entraînement : la liste et la carte n'affichent que celles-ci. Les autres régions du Maroc ne sont pas prises en charge pour l'instant.",
  },
  {
    question: "L'application utilisera-t-elle de vraies données à l'avenir ?",
    answer:
      "Oui. Le modèle pourra être ré-entraîné avec de nouvelles données de marché, puis exporté vers le serveur sans modifier l'interface.",
  },
]
