import pandas as pd
import joblib as jl


from sklearn.metrics import(accuracy_score,classification_report,confusion_matrix)


# This loads in the trained model
model = jl.load("model/clothing_model.joblib")


# This loads in the testing dataset
dataframe = pd.read_csv("data/", keep_default_na=False)


weather_data_test = dataframe[["temperature", "humidity", "precipitation"]]
target_columns = dataframe[["clothing_based_on_temperature", "clothing_based_on_humidity", "clothing_based_on_precipitation"]]

clothing_test = df[target_columns]

predictions = model.predict(weather_data_test)

output_names = ["Temperature Clothing", "Humidity Clothing", "Precipitation Clothing"]

# Stores individual accuracy scores
accuracy_scores = []

# This evaluates the accuracy of each output separately
for i, column in enumerate(target_columns):

    actual = y_test[column]
    predicted = predictions[:, i]

    accuracy = accuracy_score(actual, predicted)

    accuracy_scores.append(accuracy)

    print("\n" + "=" * 50)
    print(output_names[i])
    print("=" * 50)

    print(f"Accuracy: {accuracy:.2%}")

    print("\nClassification Report:")
    print(classification_report(
        actual,
        predicted,
        zero_division=0
    ))

    print("\nConfusion Matrix:")
    print(confusion_matrix(actual, predicted))

# Calculate average accuracy
average_accuracy = np.mean(accuracy_scores)

# Calculate accuracy with all three
# recommendations must be correct
exact_match_accuracy = np.mean(
    np.all(
        y_test.to_numpy() == predictions,
        axis=1
    )
)

# Displays overall results
print("\n" + "=" * 50)
print("OVERALL MODEL PERFORMANCE")
print("=" * 50)

print(f"Average Accuracy: {average_accuracy:.2%}")

print(
    f"Exact Match Accuracy: "
    f"{exact_match_accuracy:.2%}"
)


