import pickle
import numpy as np

# Load trained model
model = pickle.load(open("models/diabetes_model.pkl", "rb"))

def predict_diabetes(data):
    
    data = np.array(data).reshape(1, -1)

    # Prediction
    prediction = model.predict(data)

    # Probability
    probability = model.predict_proba(data)

    diabetes_prob = probability[0][1]

    if prediction[0] == 1:
        risk = "High Risk of Diabetes"
    else:
        risk = "Low Risk of Diabetes"

    return {
        "risk": risk,
        "probability": round(diabetes_prob * 100, 2)
    }


# Sample input
if __name__ == "__main__":

    sample_input = [2, 120, 70, 20, 85, 30.5, 0.45, 35]

    result = predict_diabetes(sample_input)

    print("Input:", sample_input)
    print("Risk Level:", result["risk"])
    print("Diabetes Probability:", result["probability"], "%")