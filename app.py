from flask import Flask, render_template, request
from deep_translator import GoogleTranslator
import json
import os

app = Flask(__name__)

HISTORY_FILE = "history.json"

# 📜 charger l'historique
def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

# 💾 sauvegarder l'historique
def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=4)

history = load_history()

@app.route('/')
def home():
    return render_template('index.html', history=history)

@app.route('/translate', methods=['POST'])
def translate():
    try:
        text = request.form.get('text', '').strip()
        direction = request.form.get('direction')

        if not text:
            return render_template('index.html', result="⚠️ Texte vide", history=history)

        if direction == "fr-en":
            source, target = "fr", "en"
        elif direction == "en-fr":
            source, target = "en", "fr"
        elif direction == "fr-es":
            source, target = "fr", "es"
        else:
            source, target = "auto", "en"

        result = GoogleTranslator(source=source, target=target).translate(text)

        # 📜 ajout historique
        history.insert(0, {
            "text": text,
            "result": result
        })

        # limiter à 10
        if len(history) > 10:
            history.pop()

        # 💾 sauvegarde fichier
        save_history(history)

        return render_template('index.html', result=result, history=history)

    except Exception:
        return render_template('index.html', result="⚠️ Erreur serveur", history=history)

if __name__ == "__main__":
    app.run(debug=True)