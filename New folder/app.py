from flask import Flask, render_template, request, jsonify
import mysql.connector
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from nltk.stem import WordNetLemmatizer

nltk.download('punkt')
nltk.download('stopwords')

app = Flask(__name__)
stop_words = set(stopwords.words("english"))
lemmatizer = WordNetLemmatizer()

def preprocess(text):
    tokens = word_tokenize(text.lower())
    cleaned = [
        lemmatizer.lemmatize(word)
        for word in tokens
        if word.isalnum() and word not in stop_words
    ]
    return cleaned
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="R@jesh@6304",
        database="college_chatbot"
    )

def get_bot_response(user_msg):
    tokens = preprocess(user_msg)

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT keywords, response FROM intents")
    data = cursor.fetchall()
    conn.close()

    best_score = 0
    best_response = None

    for keywords, response in data:
        keyword_list = keywords.split(",")
        matched = set(tokens).intersection(set(keyword_list))
        score = len(matched) / max(len(tokens),1)

        if score > best_score:
            best_score = score
            best_response = response

    if best_score >= 0.3:
        return {
            "response": best_response,
            "confidence": round(best_score * 100, 2)
        }
    else:
        return {
            "response": "Sorry, I’m not confident about that. Please contact the office.",
            "confidence": 0
        }

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_msg = request.json["message"]
    return jsonify(get_bot_response(user_msg))

if __name__ == "__main__":
    app.run(debug=True)
