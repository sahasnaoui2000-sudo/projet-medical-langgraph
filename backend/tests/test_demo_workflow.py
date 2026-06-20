from fastapi.testclient import TestClient

from backend.app.api import app


client = TestClient(app)


def test_complete_consultation_workflow():
    start = client.post(
        "/consultation/start",
        json={
            "patient_name": "Patient Demo",
            "patient_age": "25",
            "patient_context": "Test de demonstration",
        },
    )
    assert start.status_code == 200
    consultation = start.json()
    assert len(consultation["questions"]) == 5

    consultation_id = consultation["consultation_id"]
    answers = client.post(
        f"/consultation/{consultation_id}/answers",
        json={
            "answers": [
                "25 ans",
                "Toux et fatigue",
                "3 jours",
                "Fievre moderee sans essoufflement",
                "Aucun antecedent connu",
            ]
        },
    )
    assert answers.status_code == 200
    ans_json = answers.json()
    assert ans_json["status"] == "awaiting_physician_review"
    assert "Synthese clinique preliminaire" in ans_json["diagnostic_summary"]
    assert "suggested_treatment" in ans_json
    assert "clinical_notes" in ans_json

    # Test the manual on-demand suggestion generation API endpoint
    suggestions = client.post(f"/consultation/{consultation_id}/suggest-review")
    assert suggestions.status_code == 200
    sugg_data = suggestions.json()
    assert "suggested_treatment" in sugg_data
    assert "clinical_notes" in sugg_data

    review = client.post(
        f"/consultation/{consultation_id}/review",
        json={
            "physician_name": "Dr Demo",
            "physician_treatment": "Repos, hydratation et surveillance.",
            "physician_notes": "Validation humaine de demonstration.",
        },
    )
    assert review.status_code == 200
    result = review.json()
    assert result["status"] == "completed"
    assert "Ce systeme ne remplace pas une consultation medicale." in result["final_report"]


def test_exactly_five_answers_are_required():
    start = client.post(
        "/consultation/start",
        json={"patient_name": "Patient Court", "patient_age": "30", "patient_context": ""},
    )
    consultation_id = start.json()["consultation_id"]
    response = client.post(
        f"/consultation/{consultation_id}/answers",
        json={"answers": ["Une seule reponse"]},
    )
    assert response.status_code == 422
