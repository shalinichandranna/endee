from flask import Flask, request, render_template_string, session
from sentence_transformers import SentenceTransformer
import numpy as np

app = Flask(__name__)
app.secret_key = "edu_bot_secret"

# Load educational documents
documents = []
with open("data.txt", "r") as file:
    for line in file:
        documents.append(line.strip())

# Load model
model = SentenceTransformer("all-MiniLM-L6-v2")
doc_embeddings = model.encode(documents)

html = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>AI Education Bot</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600&display=swap');

body {
    font-family: 'Poppins', sans-serif;
    margin:0; padding:0;
    background: linear-gradient(135deg,#ff9a9e,#fad0c4,#fbc2eb);
    background-size: 400% 400%;
    animation: bgAnimation 15s ease infinite;
}

@keyframes bgAnimation {
    0% {background-position:0% 50%;}
    50% {background-position:100% 50%;}
    100% {background-position:0% 50%;}
}

.container {
    max-width: 900px;
    margin: 40px auto;
    padding: 25px;
    background: rgba(255,255,255,0.95);
    border-radius: 25px;
    box-shadow: 0 15px 40px rgba(0,0,0,0.25);
}

header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    position: sticky;
    top: 0;
    background: rgba(255,255,255,0.95);
    padding: 10px 20px;
    border-radius: 25px;
    margin-bottom: 20px;
    box-shadow: 0 5px 15px rgba(0,0,0,0.1);
}

h2 {
    color: #ff6f91;
    font-size: 28px;
    animation: textFade 2s ease-in-out infinite alternate;
}

@keyframes textFade {
    0% {opacity:1;}
    100% {opacity:0.5;}
}

button.toggle-btn {
    background: #ff6f91;
    color: white;
    border: none;
    padding: 8px 15px;
    border-radius: 10px;
    cursor: pointer;
    font-weight: bold;
    transition: 0.3s;
}

button.toggle-btn:hover { background: #6a82fb; transform: scale(1.05); }

form input[type="text"] {
    width: 70%;
    padding: 12px;
    border-radius: 10px;
    border: 2px solid #ff6f91;
    margin-right: 10px;
}

form input[type="submit"] {
    background: #ff6f91;
    color:white;
    border:none;
    padding: 12px 20px;
    border-radius: 10px;
    cursor: pointer;
    font-weight: bold;
}

form input[type="submit"]:hover {
    background: #6a82fb;
    transform: scale(1.05);
}

.main-content {
    display: flex;
    flex-wrap: wrap;
    gap: 20px;
}

.results, .history {
    flex: 1 1 350px;
}

.result-card, .history-card {
    position: relative;
    padding: 15px;
    border-radius: 15px;
    color: #fff;
    margin-bottom: 15px;
    box-shadow: 0 8px 20px rgba(0,0,0,0.2);
    animation: slideIn 0.5s ease-out;
    word-wrap: break-word;
}

.result-card span.highlight {
    background-color: yellow;
    color:black;
    font-weight: bold;
}

.copy-btn {
    position: absolute;
    top: 8px; right: 8px;
    background: rgba(0,0,0,0.4);
    color:white;
    border:none;
    padding: 5px 8px;
    border-radius: 5px;
    cursor:pointer;
    font-size:12px;
    transition: 0.3s;
}

.copy-btn:hover {
    background: #6a82fb;
}

@keyframes slideIn {
    from {opacity:0; transform: translateY(-10px);}
    to {opacity:1; transform: translateY(0);}
}

.result-card:nth-child(1) {background: linear-gradient(135deg,#ff758c,#ff7eb3);}
.result-card:nth-child(2) {background: linear-gradient(135deg,#43e97b,#38f9d7);}
.result-card:nth-child(3) {background: linear-gradient(135deg,#fa709a,#fee140);}
.history-card {background: linear-gradient(135deg,#6a82fb,#fc5c7d); padding:10px; font-size:14px;}

/* Dark mode */
.dark-mode body {background: #2c3e50 !important; color:white;}
.dark-mode .container {background: rgba(0,0,0,0.85);}
.dark-mode input[type="text"], .dark-mode input[type="submit"], .dark-mode button {
    border-color:#3498db; background:#3498db; color:white;
}

/* Responsive */
@media(max-width:800px){ .main-content {flex-direction: column;} form input[type="text"]{width:100%; margin-bottom:10px;} form input[type="submit"]{width:100%;} }
</style>
</head>
<body>
<div class="container">
<header>
<h2>📚 AI Education Bot 📚</h2>
<button class="toggle-btn" onclick="toggleDarkMode()">Toggle Dark Mode</button>
</header>

<form method="post" onsubmit="showLoader()">
<input type="text" name="query" placeholder="Ask a question..." required>
<input type="submit" value="Ask">
</form>

<div id="loader" style="display:none;">⏳ Thinking...</div>

<div class="main-content">
<div class="results">
{% if results %}
  {% for res in results %}
    <div class="result-card">
      💡 {{ res|safe }}
      <button class="copy-btn" onclick="copyText(this)">Copy</button>
    </div>
  {% endfor %}
{% endif %}
</div>

<div class="history">
<h3>🕒 Search History</h3>
{% if history %}
  {% for h in history %}
    <div class="history-card">{{h|safe}}</div>
  {% endfor %}
{% else %}
  <p>No searches yet</p>
{% endif %}
</div>
</div>
</div>

<script>
function toggleDarkMode(){document.body.classList.toggle("dark-mode");}
function showLoader(){document.getElementById("loader").style.display="block";}
function copyText(btn){
    const text = btn.parentElement.innerText.replace('Copy','');
    navigator.clipboard.writeText(text);
    btn.innerText='Copied!';
    setTimeout(()=>{btn.innerText='Copy'},1000);
}
</script>
</body>
</html>
"""

@app.route("/", methods=["GET","POST"])
def search():
    results = []
    if "history" not in session:
        session["history"] = []

    if request.method == "POST":
        query = request.form["query"]
        query_embedding = model.encode([query])
        scores = np.dot(doc_embeddings, query_embedding.T)
        top_indices = np.argsort(scores[:,0])[::-1][:3]

        for idx in top_indices:
            highlighted = documents[idx]
            for word in query.split():
                highlighted = highlighted.replace(word, f"<span class='highlight'>{word}</span>")
            results.append(highlighted)

        session["history"].insert(0, f"Query: {query}<br>Answer: {', '.join([documents[i] for i in top_indices])}")
        session["history"] = session["history"][:5]
        session.modified = True

    return render_template_string(html, results=results, history=session.get("history"))

if __name__ == "__main__":
    app.run(debug=True)