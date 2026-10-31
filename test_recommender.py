
from recommender import recommend

movie = "Avatar"

results = recommend(movie)

print("Recommendations for:", movie)

for item in results:
    print(item["title"], item["similarity"])
