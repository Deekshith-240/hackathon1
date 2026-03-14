from predict import predict_diabetes

if __name__ == "__main__":

    pregnancies = float(input("Pregnancies: "))
    glucose = float(input("Glucose: "))
    bp = float(input("Blood Pressure: "))
    skin = float(input("Skin Thickness: "))
    insulin = float(input("Insulin: "))
    bmi = float(input("BMI: "))
    dpf = float(input("Diabetes Pedigree Function: "))
    age = float(input("Age: "))

    data = [
        pregnancies,
        glucose,
        bp,
        skin,
        insulin,
        bmi,
        dpf,
        age
    ]

    result = predict_diabetes(data)

    print("\nPrediction:", result)