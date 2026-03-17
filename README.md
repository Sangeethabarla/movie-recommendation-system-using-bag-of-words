# 🎬 Movie Recommendation System (NLP - Bag of Words)

## 🔷 Overview
This project is a **Content-Based Movie Recommendation System** built using Natural Language Processing (NLP) techniques. It recommends movies similar to a given movie based on their features such as genres, keywords, and overview.

The system uses the **Bag of Words (BoW)** approach to convert textual data into numerical form and **Cosine Similarity** to find similar movies.

---

## 🎯 Objective
The main objective of this project is to:
- Build a movie recommendation system using NLP
- Convert text data into vectors using Bag of Words
- Recommend similar movies based on content similarity

---

## 📁 Project Structure
movie-recommendation-system-using-bag-of-words/
│── movie_recommendation.ipynb # Main notebook
│── dataset.csv / tmdb dataset # Movie dataset
│── README.md # Documentation


---

## 📊 Dataset Information

The dataset used in this project is publicly available on Kaggle:

https://www.kaggle.com/datasets/chaitanyasood1/tmdb-5000-movies

The dataset contains movie-related information such as:
- Movie Title  
- Genres  
- Keywords  
- Cast  
- Crew  
- Overview  

👉 These features are combined to create a **text representation** of each movie.

---

## ⚙️ Technologies Used
- Python 🐍  
- Jupyter Notebook  
- Pandas  
- NumPy  
- Scikit-learn  
- NLP (Bag of Words / CountVectorizer)  

---

## 🔍 Methodology

### 🔹 1. Data Preprocessing
- Removed null values  
- Selected important features  
- Combined text features into a single column  

### 🔹 2. Text Vectorization
- Used **Bag of Words (CountVectorizer)** to convert text into vectors  

### 🔹 3. Similarity Calculation
- Applied **Cosine Similarity** to measure similarity between movies  

### 🔹 4. Recommendation
- Input: Movie name  
- Output: List of similar movies  

👉 The system recommends top similar movies based on content similarity :contentReference[oaicite:1]{index=1}

---

## 📈 Results

- The system successfully recommends similar movies based on input  
- Movies with similar genres, keywords, and cast are grouped together  
- The recommendations are relevant and meaningful  

### 🔷 Example Output
Input: `Avatar`  
Output:
- Guardians of the Galaxy  
- John Carter  
- Star Trek  
- Avengers  
- Interstellar  

---

## 🚀 How to Run

### 🔹 Step 1: Clone Repository
```bash
git clone https://github.com/Sangeethabarla/movie-recommendation-system-using-bag-of-words.git
```
### 🔹Step 2: Navigate to Folder
```bash
cd movie-recommendation-system-using-bag-of-words
```
### 🔹Step 3: Run Notebook
```bash
jupyter notebook
```
## 📊 Results

The Movie Recommendation System successfully generates relevant movie suggestions based on content similarity. By using the Bag of Words technique and Cosine Similarity, the system identifies movies with similar features such as genres, keywords, and cast.

### 🔷 Key Outcomes
- The system recommends movies similar to a given input movie  
- Movies with similar content are grouped effectively  
- Recommendations are meaningful and relevant  

### 🔷 Insights
- Content-based filtering works well for movie similarity  
- Text features play a crucial role in recommendation accuracy  
- The model performs efficiently even with a simple NLP approach  

---

## 📌 Conclusion

This project demonstrates how Natural Language Processing techniques like Bag of Words can be used to build an effective movie recommendation system. By converting textual data into numerical vectors and applying similarity measures, the system is able to recommend movies based on their content.

The project provides a strong understanding of content-based recommendation systems and highlights the importance of feature engineering and text processing in NLP applications.

---

## 🚀 Future Enhancements

- Use advanced techniques like TF-IDF and Word2Vec  
- Implement collaborative filtering for better recommendations  
- Deploy the system as a web application using Streamlit  
- Improve recommendation accuracy using deep learning models  
- Add user interface for better interaction  
