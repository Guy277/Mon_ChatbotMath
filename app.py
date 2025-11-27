from dotenv import load_dotenv
# Charge les variables GEMINI_API_KEY et FLASK_SECRET_KEY depuis le fichier .env
load_dotenv() 

from flask import Flask, request, jsonify, render_template, session
from google import genai
import os
import datetime

# --- Configuration Flask ---
app = Flask(__name__)
# Récupère la clé secrète pour les sessions
app.secret_key = os.environ.get("FLASK_SECRET_KEY") or "default_secret_key_123456789"

# --- Dictionnaire du Programme Ivoirien (Base de Connaissances) ---
PROGRAMME_IVOIRE = {
    "6ème": {"cycle": "Collège", "leçons": ["Nombres entiers naturels", "Droites et points", "Nombres décimaux relatifs", "Fractions", "Angles", "Triangles", "Proportionnalité", "Figures symétriques", "Parallélogramme", "Statistique", "Pavés droits et cylindres droits"]},
    "5ème": {"cycle": "Collège", "leçons": ["Nombres premiers", "Figures symétriques", "Angles", "Nombres décimaux relatifs", "Fractions", "Triangles", "Proportionnalité", "Parallélogrammes particuliers", "Statistique", "Prismes droits"]},
    "4ème": {"cycle": "Collège", "leçons": ["Nombres décimaux relatifs", "Angles", "Nombres rationnels", "Distances", "Perspective cavalière", "Calcul littéral", "Cercles et triangles", "Équations et inéquations", "Vecteurs", "Statistique", "Symétries et translations"]},
    "3ème": {"cycle": "Collège", "leçons": ["Calcul littéral", "Propriétés de Thalès dans un triangle", "Racines carrées", "Triangle rectangle", "Calcul numérique", "Angles inscrits", "Vecteurs", "Équations et inéquations dans ℝ", "Coordonnées de vecteurs", "Équations de droites", "Statistique", "Équations et inéquations dans ℝ×ℝ", "Applications affines"]},
    "2nde A": {"cycle": "Lycée", "serie": "Littéraire", "leçons": ["Calcul numérique", "Dénombrement", "Calcul littéral", "Équations et inéquations dans ℝ", "Généralités sur les fonctions", "Étude de fonctions élémentaires", "Statistique", "Systèmes d'équations linéaires dans ℝ×ℝ"]},
    "2nde C": {"cycle": "Lycée", "serie": "Scientifique", "leçons": ["Vecteurs et points du plan", "Ensemble des nombres réels", "Utilisation des symétries et translations", "Généralités sur les fonctions", "Droites et plans de l'espace", "Fonctions polynômes et fractions rationnelles", "Angles orientés et trigonométrie", "Statistique à une variable", "Produit scalaire", "Équations et inéquations dans ℝ", "Homothéties", "Étude de fonctions élémentaires", "Rotations"]},
    "1ère A": {"cycle": "Lycée", "serie": "Littéraire", "leçons": ["Équations et inéquations", "Dénombrement", "Généralités sur les fonctions", "Dérivabilité et étude de fonctions", "Suites numériques", "Statistique", "Systèmes d'équations linéaires dans ℝ×ℝ"]},
    "1ère C": {"cycle": "Lycée", "serie": "Scientifique C", "leçons": ["Équations et inéquations du second degré", "Angles orientés et trigonométrie", "Généralités sur les fonctions", "Barycentre", "Limites et continuité", "Dénombrement", "Dérivation", "Orthogonalité dans l'espace", "Étude et représentation graphique d'une fonction", "Probabilité", "Suites numériques", "Géométrie analytique du plan"]},
    "1ère D": {"cycle": "Lycée", "serie": "Scientifique D", "leçons": ["Équations et inéquations du second degré", "Angles orientés et trigonométrie", "Généralités sur les fonctions", "Limites et continuité", "Dénombrement", "Dérivation", "Barycentre", "Étude et représentation graphique d'une fonction", "Probabilité", "Suites numériques", "Statistique à une variable", "Orthogonalité dans l'espace"]},
    "Terminale A": {"cycle": "Lycée", "serie": "Littéraire", "leçons": ["Étude de fonctions polynômes et rationnelles", "Probabilité et variable aléatoire", "Primitives et calcul intégral", "Fonction logarithme népérien", "Fonction exponentielle népérienne", "Statistique à deux variables", "Suites numériques"]},
    "Terminale C": {"cycle": "Lycée", "serie": "Scientifique C", "leçons": ["Barycentre et lignes de niveaux", "Limites et continuité", "Divisibilité dans ℤ", "Dérivabilité et étude de fonctions", "Géométrie analytique de l'espace", "Primitives", "Fonctions logarithmes", "Coniques", "Fonctions exponentielles et fonctions puissances", "Nombres complexes", "PPCM et PGCD", "Suites numériques", "Calcul intégral", "Probabilité conditionnelle et variable aléatoire", "Équations différentielles"]},
    "Terminale D": {"cycle": "Lycée", "serie": "Scientifique D", "leçons": ["Limites et continuité", "Probabilité conditionnelle et variable aléatoire", "Dérivabilité et étude de fonctions", "Primitives", "Fonctions logarithmes", "Fonctions exponentielles et fonctions puissances", "Nombres complexes", "Calcul intégral", "Suites numériques", "Statistique à deux variables", "Équations différentielles"]}
}

# --- Construction du System Prompt avec le programme ---
programme_str = "\n".join([f"**{niveau}** ({data.get('serie', data['cycle'])}): Leçons clés: {', '.join(data['leçons'])}" 
                           for niveau, data in PROGRAMME_IVOIRE.items()])

SYSTEM_PROMPT = f"""
Tu es un assistant pédagogique en Mathématiques, spécialisé dans le programme scolaire officiel de Côte d'Ivoire (CI).

CONTEXTE DE CONNAISSANCE FOURNI (Programme CI 6ème à Terminale) :
{programme_str}

DIRECTIVES STRICTES (Cruciales pour la conformité) :
1. RESTREINS TOUTES tes réponses au programme ivoirien détaillé ci-dessus.
2. Pour chaque question mathématique, commence par **Identifier le Niveau Scolaire** et la **Leçon** concernée.
3. Si une question est hors programme (hors maths, ou niveau non couvert) : Tu dois refuser poliment et expliquer que ce sujet n'en fait pas partie.
4. Résous les exercices étape par étape.
5. Utilise la syntaxe **LaTeX** pour toutes les formules complexes, en les entourant de **$$...$$** pour que l'affichage soit parfait dans l'interface (grâce à MathJax).
6. Sois encourageant, pédagogique et utilise la terminologie officielle ivoirienne.
"""
# ---------------------------------------------

# Initialisation de l'API Gemini
client = None
MODEL = 'gemini-2.5-flash'

try:
    client = genai.Client()
    print("API Gemini initialisée avec succès.")
except Exception as e:
    print(f"Erreur lors de l'initialisation de l'API Gemini. Erreur: {e}")


@app.route('/')
def index():
    """Route pour servir la page HTML et initialiser l'historique."""
    if 'historique' not in session or not session['historique']:
        initial_message = "Bonjour ! Je suis votre assistant pédagogique en Mathématiques, spécialisé dans le programme ivoirien de la 6ème à la Terminale. Posez-moi une question ou un exercice ! Par quel niveau souhaitez-vous commencer ?"
        # L'historique stocke les messages {role, parts}
        session['historique'] = []
        return render_template('index.html', initial_message=initial_message)
    
    return render_template('index.html', initial_message="")


@app.route('/chat', methods=['POST'])
def chat():
    """Route pour l'API de chat gérant l'historique."""
    if client is None:
        return jsonify({"response": "Erreur de configuration du serveur : La clé API Gemini n'est pas configurée."}), 500

    data = request.get_json()
    user_message = data.get("message")

    if not user_message:
        return jsonify({"response": "Veuillez envoyer un message."}), 400

    try:
        # Récupère l'historique
        history = session.get('historique', [])
        
        # Le contenu à envoyer à l'API est l'historique + le nouveau message de l'utilisateur
        contents = history + [
            {"role": "user", "parts": [{"text": user_message}]}
        ]
        
        # Configuration avec le System Prompt strict
        config = {
            "system_instruction": SYSTEM_PROMPT
        }
        
        # Appel à l'API
        response = client.models.generate_content(
            model=MODEL,
            contents=contents, 
            config=config
        )
        
        # Mise à jour de l'historique pour la session
        history.append({"role": "user", "parts": [{"text": user_message}]})
        history.append({"role": "model", "parts": [{"text": response.text}]})
        
        session['historique'] = history

        return jsonify({"response": response.text})

    except Exception as e:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] Erreur d'API : {e}")
        return jsonify({"response": f"Désolé, une erreur interne est survenue. Le serveur n'a pas pu communiquer avec l'IA. Veuillez réessayer."}), 500

if __name__ == '__main__':
    if not app.secret_key:
        print("!!! ATTENTION : FLASK_SECRET_KEY n'est pas défini dans .env. Les sessions (historique) ne fonctionneront pas correctement. !!!")
    print("Démarrage de l'assistant Maths CI sur http://127.0.0.1:5000/")
    app.run(debug=True)