from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline


def train_kmeans(X, clusters=3):
    """
    Perform K-Means clustering on numerical data.
    """

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("kmeans", KMeans(
            n_clusters=clusters,
            random_state=42,
            n_init=10
        ))
    ])

    model.fit(X)

    return model


def predict_clusters(model, X):
    return model.predict(X)


def get_cluster_centers(model):
    return model.named_steps["kmeans"].cluster_centers_