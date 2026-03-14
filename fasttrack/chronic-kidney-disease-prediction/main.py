from predict import predict_ckd
from train_model import train_and_save_model

if __name__ == "__main__":

    sample_input = [
        48,   # age
        80,   # bp
        1.02, # sg
        1,    # al
        0,    # su
        1,    # rbc
        1,    # pc
        0,    # pcc
        0,    # ba
        121,  # bgr
        36,   # bu
        1.2,  # sc
        135,  # sod
        4.5,  # pot
        15,   # hemo
        44,   # pcv
        7800, # wc
        5.2,  # rc
        1,    # htn
        0,    # dm
        0,    # cad
        1,    # appet
        0,    # pe
        0     # ane
    ]

    model, accuracy = train_and_save_model()
    result = predict_ckd(sample_input, model=model)

    print("\nInput:", sample_input)
    print("Model Accuracy:", round(accuracy * 100, 2), "%")
    print("Risk Level:", result["risk"])
    print("CKD Probability:", result["probability"], "%")