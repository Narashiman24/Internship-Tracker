from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def calculate_resume_score(resume_text, job_description):
    """
    Score how well a resume matches a job description using TF-IDF cosine similarity.

    Both inputs are converted to TF-IDF vectors and the cosine distance between
    them is computed. The result is a 0–100 score where 100 means the two texts
    share identical vocabulary weighting.

    Returns 0 if either input is empty (nothing to compare).
    """
    if not resume_text.strip() or not job_description.strip():
        return 0

    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf_matrix = vectorizer.fit_transform([resume_text, job_description])

    similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]

    # Round to one decimal place so the dashboard score column looks clean
    return round(float(similarity) * 100, 1)
