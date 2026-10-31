
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Load movie dataset
movies = pd.read_csv("data/tmdb_5000_movies.csv")


# Convert JSON-style columns into readable text
import ast

def extract_names(value):
    try:
        data = ast.literal_eval(value)
        return " ".join(item["name"] for item in data)
    except:
        return ""


# Process genres and keywords
movies["genres"] = movies["genres"].apply(extract_names)
movies["keywords"] = movies["keywords"].apply(extract_names)

# Combine features for Bag of Words
movies["BigString"] = (
    movies["genres"] + " " + movies["keywords"]
)

# Fill missing values
movies["BigString"] = movies["BigString"].fillna("")

# Create Bag of Words matrix
count = CountVectorizer()
count_matrix = count.fit_transform(movies["BigString"])

# Calculate cosine similarity
cosine_sim = cosine_similarity(count_matrix, count_matrix)


# Recommendation function
def recommend(movie_title, number=10):

    matching_movies = movies[
        movies["title"].str.lower() == movie_title.lower()
    ]

    if matching_movies.empty:
        return []

    movie_index = matching_movies.index[0]

    scores = list(enumerate(cosine_sim[movie_index]))

    scores = sorted(
        scores,
        key=lambda x: x[1],
        reverse=True
    )

    scores = scores[1:number + 1]

    recommendations = []

    for index, score in scores:
        recommendations.append({
            "title": movies.iloc[index]["title"],
            "movie_id": movies.iloc[index]["id"],
            "similarity": round(float(score), 3),
            "overview": movies.iloc[index]["overview"],
            "rating": movies.iloc[index]["vote_average"]
        })

    return recommendations
