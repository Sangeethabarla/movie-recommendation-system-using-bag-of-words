# 🎬 CineMatch — Movie Recommendation System (NLP)

A **Content-Based Movie Recommendation System** built with **Natural Language Processing (Bag-of-Words)**, **Cosine Similarity**, and a dark cinematic **Streamlit** web UI (`CineMatch`).

Given any movie from the TMDB 5000 dataset, CineMatch analyzes its **genres** and **keywords**, computes cosine similarity on-demand, and surfaces the most similar films with match scores, sorting, and full movie profiles.

---

## ✨ Features

- **NLP Recommendation Engine** — Uses `CountVectorizer` (Bag-of-Words) and cosine similarity over combined movie genres and keywords.
- **Memory-Efficient Inference** — Computes similarity per query (~38 KB) instead of allocating a dense `4803 × 4803` matrix (~184 MB), keeping startup fast and free-tier deployment friendly.
- **Interactive Discovery UI** — Filter by genre, search 4,800+ movies, jump in via quick-pick chips, and sort results by Match Score, Rating, or Release Year.
- **Movie Profile Pages** — View full synopses, ratings, vote counts, box office figures, and one-click *More Like This* recommendations.
- **Zero External API Dependency** — Styled genre-tinted poster cards load instantaneously offline and on every deployment.

---

## 📁 Project Structure

```text
movie-recommendation-system/
├── .streamlit/
│   └── config.toml                                 # Dark/gold theme & server defaults
├── assets/
│   └── style.css                                   # Custom responsive UI styling
├── data/
│   └── tmdb_5000_movies.csv                        # TMDB 5000 movies dataset
├── app.py                                          # CineMatch Streamlit application
├── recommender.py                                  # Bag-of-Words similarity engine
├── test_recommender.py                             # Quick CLI smoke test
├── movie-recommendation-system-using-bag-of-wor.ipynb  # Exploratory NLP notebook
├── requirements.txt                                # Python dependencies
└── README.md
```

---

## ⚙️ Tech Stack

- **Python 3.11+**
- **Streamlit** (Web UI & caching)
- **Pandas & NumPy** (Data preprocessing)
- **Scikit-learn** (`CountVectorizer`, `cosine_similarity`)

---

## 🚀 Run Locally

1. **Clone the repository**
   ```bash
   git clone https://github.com/Sangeethabarla/movie-recommendation-system-using-bag-of-words.git
   cd movie-recommendation-system-using-bag-of-words
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the smoke test** *(optional)*
   ```bash
   python test_recommender.py
   ```

4. **Launch the app**
   ```bash
   streamlit run app.py
   ```
   Open `http://localhost:8501` in your browser.

---

## ☁️ Deploy on Streamlit Community Cloud

1. Push this repository to GitHub (make sure `.streamlit/secrets.toml` stays ignored by `.gitignore`).
2. Visit [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app** and select:
   - **Repository:** `Sangeethabarla/movie-recommendation-system-using-bag-of-words`
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. Click **Deploy!** — Streamlit Cloud will install `requirements.txt` and launch CineMatch automatically.

---

## 📊 Dataset

This project uses the [TMDB 5000 Movie Dataset](https://www.kaggle.com/datasets/chaitanyasood1/tmdb-5000-movies) containing 4,803 movies with titles, genres, keywords, overviews, ratings, release dates, runtimes, and revenue.
