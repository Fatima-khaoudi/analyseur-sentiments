from textblob import TextBlob

def analyser_sentiment(texte):
    blob = TextBlob(texte)
    score = blob.sentiment.polarity  # Valeur entre -1 et 1
    if score > 0.05:
        return "Positif"
    elif score < -0.05:
        return "Négatif"
    else:
        return "Neutre"
