from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline


def perform_pca(X, components=2):
    """
    Reduce the dimensionality of numerical data using PCA.
    """

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("pca", PCA(n_components=components))
    ])

    reduced_data = model.fit_transform(X)

    return model, reduced_data


def explained_variance(model):
    print("Explained Variance Ratio:", model.named_steps["pca"].explained_variance_ratio_)
    return model.named_steps["pca"].explained_variance_ratio_