from diagnostic import get_embedder, predict_triage, train_demo_model


if __name__ == "__main__":
    symptoms = [
        "Fever",
        "Dry cough",
        "Chest pain",
        "Fatigue",
    ]

    vitals = {
        "heart_rate": 110,
        "blood_pressure": 145,
        "oxygen_levels": 90,
        "temperature": 102.0,
    }

    embedder = get_embedder()
    model, model_source = train_demo_model(embedder)
    result = predict_triage(symptoms, vitals, embedder, model)

    print("Symptoms:", symptoms)
    print("Vitals:", vitals)
    print("Embedding source:", embedder.source)
    print("Classifier source:", model_source)
    print("Triage:", result["triage"])
    print("Probabilities:", result["probabilities"])
