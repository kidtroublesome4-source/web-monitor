from flask import Flask, render_template
from hn_scraper import scrape_hn_newest

app = Flask(__name__)

@app.route("/")        
def index():
    stories = scrape_hn_newest()
    return render_template("index.html", stories=stories)

if __name__ == "__main__":
    app.run(debug=True)