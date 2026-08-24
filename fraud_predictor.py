import os
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder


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


class FraudRiskPredictor:

    def __init__(self):

        self.model = None
        self.encoder = None

        self.train()

    def train(self):

        if not os.path.exists(TRAINING_FILE):

            raise FileNotFoundError(
                f"Training file not found: {TRAINING_FILE}"
            )

        df = pd.read_csv(
            TRAINING_FILE
        )

        X = df[FEATURES]

        y = df["risk"]

        self.encoder = LabelEncoder()

        y_encoded = self.encoder.fit_transform(y)

        self.model = RandomForestClassifier(
            n_estimators=200,
            random_state=42,
            class_weight="balanced"
        )

        self.model.fit(
            X,
            y_encoded
        )

    def predict(self, verification_result):

        features = verification_result.get(
            "features",
            {}
        )

        matches = verification_result.get(
            "matches",
            {}
        )

        def field_match(field):

            data = matches.get(
                field,
                {}
            )

            return 1 if data.get(
                "status"
            ) == "MATCH" else 0

        row = {

            "number_of_matches":
                features.get(
                    "number_of_matches",
                    0
                ),

            "number_of_mismatches":
                features.get(
                    "number_of_mismatches",
                    0
                ),

            "number_of_missing_fields":
                features.get(
                    "number_of_missing_fields",
                    0
                ),

            "critical_mismatch":
                features.get(
                    "critical_mismatch",
                    0
                ),

            "land_area_difference":
                features.get(
                    "land_area_difference",
                    0.0
                ),

            "owner_match":
                field_match(
                    "உரிமையாளர்"
                ),

            "patta_match":
                field_match(
                    "பட்டா எண்"
                ),

            "survey_match":
                field_match(
                    "சர்வே எண்"
                ),

            "village_match":
                field_match(
                    "வருவாய் கிராமம்"
                ),

            "taluk_match":
                field_match(
                    "வட்டம்"
                ),

            "district_match":
                field_match(
                    "மாவட்டம்"
                )
        }

        X = pd.DataFrame(
            [row],
            columns=FEATURES
        )

        prediction = self.model.predict(
            X
        )[0]

        probabilities = self.model.predict_proba(
            X
        )[0]

        predicted_risk = self.encoder.inverse_transform(
            [prediction]
        )[0]

        probability_dict = {}

        for index, class_name in enumerate(
            self.encoder.classes_
        ):

            probability_dict[class_name] = round(
                float(probabilities[index]) * 100,
                2
            )

        return {

            "risk": predicted_risk,

            "probabilities":
                probability_dict,

            "features":
                row
        }


def predict_fraud_risk(
    verification_result
):

    predictor = FraudRiskPredictor()

    return predictor.predict(
        verification_result
    )