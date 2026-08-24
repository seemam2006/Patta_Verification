import os
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import accuracy_score, classification_report


TRAINING_FILE = os.path.join(
    "database",
    "fraud_training_data.csv"
)


FEATURES = [
    "number_of_matches",
    "number_of_mismatches",
    "number_of_missing_fields",
    "critical_mismatch",
    "land_area_difference",
    "owner_match",
    "patta_match",
    "survey_match",
    "village_match",
    "taluk_match",
    "district_match"
]


def train_model():

    print("=" * 60)
    print("STARTING FRAUD RISK ML MODEL")
    print("=" * 60)

    if not os.path.exists(TRAINING_FILE):

        print("ERROR: Training dataset not found.")
        print("Expected:", TRAINING_FILE)

        return

    print("Training dataset found.")
    print("Loading dataset...")

    df = pd.read_csv(
        TRAINING_FILE
    )

    print(
        "Number of training records:",
        len(df)
    )

    X = df[FEATURES]

    y = df["risk"]

    encoder = LabelEncoder()

    y_encoded = encoder.fit_transform(
        y
    )

    X_train, X_test, y_train, y_test = train_test_split(

        X,
        y_encoded,

        test_size=0.25,

        random_state=42,

        stratify=y_encoded
    )

    print("Training Random Forest model...")

    model = RandomForestClassifier(

        n_estimators=200,

        random_state=42,

        class_weight="balanced"
    )

    model.fit(
        X_train,
        y_train
    )

    predictions = model.predict(
        X_test
    )

    accuracy = accuracy_score(
        y_test,
        predictions
    )

    print()
    print("=" * 60)
    print("FRAUD RISK MODEL TRAINING COMPLETED")
    print("=" * 60)

    print(
        f"Accuracy: {accuracy * 100:.2f}%"
    )

    print()
    print("Risk Classes:")

    for class_name in encoder.classes_:

        print(
            "-",
            class_name
        )

    print()
    print("Classification Report")
    print("-" * 60)

    print(
        classification_report(
            y_test,
            predictions,
            target_names=encoder.classes_,
            zero_division=0
        )
    )

    print("=" * 60)


if __name__ == "__main__":

    train_model()