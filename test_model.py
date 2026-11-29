import pandas as pd
import joblib as jl


from sklearn.metrics import(accuracy_score,classification_report,confusion_matrix)


# This loads in the trained model
model = jl.load("model/clothing_model.joblib")


# This loads in the testing dataset
dataframe = pd.read_csv("data/", keep_default_na=False)


weather_data_test = dataframe[["temperature", "humidity", "precipitation"]]
clothing_test = dataframe["clothing"]


prediction = model.predict(weather_data_test)


accuracy = accuracy_score(clothing_test, prediction)
print(f"Accuracy: {accuracy:.2%}")


print("\nThis is what the user should wear based on the received weather data:")
print(classification_report (
    clothing_test,
    prediction,
    labels = model.classes_
))
