import pandas as pd
import joblib as jl
from pathlib import Path


# First import for the model; this makes sure that model is able to perform predictions on new data.
from sklearn.tree import DecisionTreeClassifier


# Soon, I realized when I needed to make some changes in order to
# have my code be able to just have the user input their location
# to give to the model to give to the API to get the weather data,
# and then have the model make a prediction based on that data. So
# these are the other imports I had to make to make it possible.
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline


dataframe = pd.read_csv("data/weather_data.csv", keep_default_na=False)

# Input features
X = dataframe[["temperature", "humidity", "precipitation"]]
# Clothing Classifications
Y = dataframe[["clothing_based_on_temperature", "clothing_based_on_humidity", "clothing_based_on_precipitation"]]


# I originally had this, but I made a bunch of changes once I realized that
# I needed to implement more functionality to make the model work with data
# retrieval from the API.
#model = DecisionTreeClassifier(max_depth=5, random_state=42)


# model.fit(X, Y)


#jl.dump(
    #{"model": model, "features": list(X.columns)},
    #"model/clothing_model.joblib"
#)


#print("Model trained and saved!")


# This is the updated code
preprocessor = ColumnTransformer(
    transformers=[
        (
            "precipitation",
            OneHotEncoder(handle_unknown="error"),
            ["precipitation"]
        )
    ],
    remainder="passthrough"
)


model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", DecisionTreeClassifier(
        max_depth=5,
        random_state=42
    ))
])


model.fit(X, Y)

# Create models directory if it doesn't exist
Path("models").mkdir(exist_ok=True)
# Saves trained model
jl.dump(model, "model/clothing_model.joblib")


print ("The model has been successfully trained and saved.")
