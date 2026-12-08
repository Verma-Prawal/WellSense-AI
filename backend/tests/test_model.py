from app.model import predict_conditions


def test_known_symptoms_return_expected_top_condition():
    predictions = predict_conditions(["fever", "cough", "fatigue"])
    assert len(predictions) >= 1
    assert predictions[0].condition == "Flu"


def test_predictions_are_sorted_descending_by_confidence():
    predictions = predict_conditions(["headache", "nausea", "light sensitivity"])
    confidences = [p.confidence for p in predictions]
    assert confidences == sorted(confidences, reverse=True)


def test_confidence_scores_are_within_valid_percentage_range():
    predictions = predict_conditions(["burning urination", "frequent urination"])
    for p in predictions:
        assert 0 <= p.confidence <= 100


def test_returns_at_most_top_k_predictions():
    predictions = predict_conditions(["fever", "cough"], top_k=2)
    assert len(predictions) <= 2


def test_unrecognised_symptoms_return_no_predictions():
    predictions = predict_conditions(["purple elephants", "time travel"])
    assert predictions == []


def test_empty_symptom_list_returns_no_predictions():
    assert predict_conditions([]) == []


def test_whitespace_only_symptoms_return_no_predictions():
    assert predict_conditions(["   ", ""]) == []
