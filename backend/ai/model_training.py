import os

import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

from xgboost import XGBClassifier

from ai.reference_stats import save_reference_stats


# =============================================================
# PATHS
# =============================================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

TRAINING_DATA_PATH = os.path.join(
    os.path.dirname(BASE_DIR),
    "pricewise_training_data.csv",
)

MODEL_DIR = os.path.join(
    BASE_DIR,
    "models",
)

MODEL_PATH = os.path.join(
    MODEL_DIR,
    "xgboost_recommender.pkl",
)


# =============================================================
# MODEL FEATURES
# =============================================================

FEATURE_COLUMNS = [
    "price_score",
    "rating_score",
    "reviews_score",
    "availability_score",
]

TARGET_COLUMN = "recommendation_label"


# =============================================================
# LOAD TRAINING DATA
# =============================================================

def load_training_data():
    """
    Load the prepared PriceWise training dataset.
    """

    if not os.path.exists(TRAINING_DATA_PATH):
        raise FileNotFoundError(
            "Training dataset was not found at:\n"
            f"{TRAINING_DATA_PATH}"
        )

    df = pd.read_csv(
        TRAINING_DATA_PATH
    )

    print("\n================================")
    print("TRAINING DATA")
    print("================================")

    print(
        f"Products loaded: {len(df)}"
    )

    return df


# =============================================================
# VALIDATE TRAINING DATA
# =============================================================

def validate_training_data(df):
    """
    Make sure all columns required for training and
    reference statistics are available.
    """

    required_columns = [
        "product_type",
        "price",
        "rating",
        "reviews_count",
        "availability",
        TARGET_COLUMN,
        *FEATURE_COLUMNS,
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing training columns: "
            f"{missing_columns}"
        )

    return df


# =============================================================
# PREPARE REFERENCE STATISTICS
# =============================================================

def prepare_reference_statistics(df):
    """
    Create historical statistics for each product type.

    These values will later be reused during live search
    instead of recalculating category statistics from only
    the current search results.
    """

    stats_df = df.copy()

    # Make sure numeric columns are numeric
    stats_df["price"] = pd.to_numeric(
        stats_df["price"],
        errors="coerce",
    )

    stats_df["reviews_count"] = pd.to_numeric(
        stats_df["reviews_count"],
        errors="coerce",
    )

    # Remove invalid rows for statistics
    stats_df = stats_df.dropna(
        subset=[
            "product_type",
            "price",
            "reviews_count",
        ]
    )

    stats_df = stats_df[
        stats_df["price"] > 0
    ]

    stats_df = stats_df[
        stats_df["reviews_count"] >= 0
    ]

    # reviews_log is required by reference_stats.py
    stats_df["reviews_log"] = np.log1p(
        stats_df["reviews_count"]
    )

    # Save:
    # ai/models/recommendation_stats.json
    stats = save_reference_stats(
        stats_df
    )

    return stats


# =============================================================
# PREPARE MODEL DATA
# =============================================================

def prepare_model_data(df):
    """
    Prepare X and y for XGBoost training.
    """

    model_df = df.copy()

    # Convert features to numeric
    for column in FEATURE_COLUMNS:
        model_df[column] = pd.to_numeric(
            model_df[column],
            errors="coerce",
        )

    model_df[TARGET_COLUMN] = pd.to_numeric(
        model_df[TARGET_COLUMN],
        errors="coerce",
    )

    # Remove rows containing invalid model values
    model_df = model_df.dropna(
        subset=[
            *FEATURE_COLUMNS,
            TARGET_COLUMN,
        ]
    )

    # Target must be integer classes:
    # 0 = Low
    # 1 = Medium
    # 2 = High
    model_df[TARGET_COLUMN] = (
        model_df[TARGET_COLUMN]
        .astype(int)
    )

    X = model_df[
        FEATURE_COLUMNS
    ].copy()

    y = model_df[
        TARGET_COLUMN
    ].copy()

    print("\n================================")
    print("MODEL DATA")
    print("================================")

    print(
        f"Products available for training: {len(model_df)}"
    )

    print("\nRecommendation labels:")

    print(
        y.value_counts()
        .sort_index()
    )

    return X, y


# =============================================================
# TRAIN / TEST SPLIT
# =============================================================

def split_data(X, y):
    """
    Create stratified 80/20 training and testing sets.
    """

    X_train, X_test, y_train, y_test = (
        train_test_split(
            X,
            y,
            test_size=0.20,
            random_state=42,
            stratify=y,
        )
    )

    print("\n================================")
    print("TRAIN / TEST SPLIT")
    print("================================")

    print(
        f"Training products: {len(X_train)}"
    )

    print(
        f"Testing products: {len(X_test)}"
    )

    return (
        X_train,
        X_test,
        y_train,
        y_test,
    )


# =============================================================
# CREATE XGBOOST MODEL
# =============================================================

def create_model():
    """
    Create the XGBoost multiclass recommendation model.
    """

    model = XGBClassifier(
        objective="multi:softprob",
        num_class=3,

        n_estimators=200,
        max_depth=4,
        learning_rate=0.05,

        subsample=0.8,
        colsample_bytree=0.8,

        eval_metric="mlogloss",

        random_state=42,

        n_jobs=-1,
    )

    return model


# =============================================================
# TRAIN MODEL
# =============================================================

def train_model(
    model,
    X_train,
    y_train,
):
    """
    Train XGBoost.
    """

    print("\n================================")
    print("TRAINING XGBOOST")
    print("================================")

    model.fit(
        X_train,
        y_train,
    )

    print(
        "Model training completed successfully."
    )

    return model


# =============================================================
# EVALUATE MODEL
# =============================================================

def evaluate_model(
    model,
    X_test,
    y_test,
):
    """
    Evaluate the trained model on the held-out test set.
    """

    predictions = model.predict(
        X_test
    )

    accuracy = accuracy_score(
        y_test,
        predictions,
    )

    print("\n================================")
    print("MODEL EVALUATION")
    print("================================")

    print(
        f"Accuracy: {accuracy:.4f}"
    )

    print(
        f"Accuracy Percentage: "
        f"{accuracy * 100:.2f}%"
    )

    print("\nClassification Report:")

    print(
        classification_report(
            y_test,
            predictions,
            target_names=[
                "Low",
                "Medium",
                "High",
            ],
            zero_division=0,
        )
    )

    print("Confusion Matrix:")

    print(
        confusion_matrix(
            y_test,
            predictions,
        )
    )

    return accuracy


# =============================================================
# FEATURE IMPORTANCE
# =============================================================

def show_feature_importance(model):
    """
    Display XGBoost feature importance.
    """

    print("\n================================")
    print("FEATURE IMPORTANCE")
    print("================================")

    importance = model.feature_importances_

    feature_importance = sorted(
        zip(
            FEATURE_COLUMNS,
            importance,
        ),
        key=lambda item: item[1],
        reverse=True,
    )

    for feature, score in feature_importance:
        print(
            f"{feature}: {score:.6f}"
        )


# =============================================================
# SAVE MODEL
# =============================================================

def save_model(model):
    """
    Save the trained XGBoost model and metadata.
    """

    os.makedirs(
        MODEL_DIR,
        exist_ok=True,
    )

    model_package = {
        "model": model,

        "features": FEATURE_COLUMNS,

        "labels": {
            0: "Low",
            1: "Medium",
            2: "High",
        },
    }

    joblib.dump(
        model_package,
        MODEL_PATH,
    )

    print("\n================================")
    print("MODEL SAVED")
    print("================================")

    print(
        f"Path: {MODEL_PATH}"
    )


# =============================================================
# MAIN TRAINING PIPELINE
# =============================================================

def main():
    print("\n================================")
    print("PRICEWISE AI MODEL TRAINING")
    print("================================")

    # ---------------------------------------------------------
    # STEP 1
    # LOAD DATA
    # ---------------------------------------------------------

    df = load_training_data()

    # ---------------------------------------------------------
    # STEP 2
    # VALIDATE DATA
    # ---------------------------------------------------------

    df = validate_training_data(
        df
    )

    # ---------------------------------------------------------
    # STEP 3
    # CREATE REFERENCE STATISTICS
    # ---------------------------------------------------------

    print("\n================================")
    print("REFERENCE STATISTICS")
    print("================================")

    prepare_reference_statistics(
        df
    )

    # ---------------------------------------------------------
    # STEP 4
    # PREPARE MODEL FEATURES
    # ---------------------------------------------------------

    X, y = prepare_model_data(
        df
    )

    # ---------------------------------------------------------
    # STEP 5
    # TRAIN / TEST SPLIT
    # ---------------------------------------------------------

    (
        X_train,
        X_test,
        y_train,
        y_test,
    ) = split_data(
        X,
        y,
    )

    # ---------------------------------------------------------
    # STEP 6
    # CREATE MODEL
    # ---------------------------------------------------------

    model = create_model()

    # ---------------------------------------------------------
    # STEP 7
    # TRAIN MODEL
    # ---------------------------------------------------------

    model = train_model(
        model,
        X_train,
        y_train,
    )

    # ---------------------------------------------------------
    # STEP 8
    # EVALUATE MODEL
    # ---------------------------------------------------------

    evaluate_model(
        model,
        X_test,
        y_test,
    )

    # ---------------------------------------------------------
    # STEP 9
    # FEATURE IMPORTANCE
    # ---------------------------------------------------------

    show_feature_importance(
        model
    )

    # ---------------------------------------------------------
    # STEP 10
    # SAVE MODEL
    # ---------------------------------------------------------

    save_model(
        model
    )

    print("\n================================")
    print("TRAINING PIPELINE COMPLETE")
    print("================================")

    print(
        "\nGenerated files:"
    )

    print(
        f"1. {MODEL_PATH}"
    )

    print(
        "2. "
        + os.path.join(
            MODEL_DIR,
            "recommendation_stats.json",
        )
    )


if __name__ == "__main__":
    main()