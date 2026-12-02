import pandas as pd
import joblib as jl


import tkinter as tk
from tkinter import ttk
import threading as th


from weather_API_requests_code import location_coordinates, get_weather_data # Changed

# Load the trained model
model = jl.load("model/clothing_model.joblib") # Added


def get_recommendation():

    city = city_entry.get().strip()
    state = state_entry.get().strip()

    if not city or not state:
        result_label.config(
            text="Please enter both a city and state."
        )
        return


    result_label.config(text="Retrieving weather...")
    recommend_button.config(state="disabled")


    # Run API requests without freezing the GUI
    th.Thread(
        target=fetch_and_predict,
        args=(city, state),
        daemon=True
    ).start()


def fetch_and_predict(city, state):
    try:
        # Convert city/state into coordinates
        latitude, longitude = location_coordinates(city, state)


        # Retrieve weather from NWS
        weather = get_weather_data(latitude, longitude)


        # Prepare weather data for the classifier
        weather_df = pd.DataFrame([{
            "temperature": weather["temperature"],
            "humidity": weather["humidity"],
            "precipitation_mm": weather["precipitation_mm"]
        }])


        # Predict all three clothing categories
        prediction = model.predict(weather_df)[0]

        # Retrieve individual recommendations
        clothing_based_on_temperature = prediction[0]
        clothing_based_on_humidity = prediction[1]
        clothing_based_on_precipitation = prediction[2]


        result = (
            f"Weather for {city}, {state}\n\n"
            f"Temperature: {weather['temperature']}°F\n"
            f"Humidity: {weather['humidity']}%\n"
            f"Condition: {weather['precipitation_mm']}\n\n"
            
            f"Recommended Clothing:\n\n"
            f"Clothing Recommendation Based On Temperature:\n"
            f"{clothing_based_on_temperature}\n\n"
            f"Clothing Recommendation Based On Humidity:\n"
            f"{clothing_based_on_humidity}\n\n"
            f"Clothing Recommendation Based On Precipitation (rain or snow):\n"
            f"{clothing_based_on_precipitation}\n\n"
        )


    except Exception as error:
        result = (
            f"Unable to get recommendation:\n"
            f"{error}"
        )


    # Update Tkinter widgets on the main GUI thread
    root.after(0, lambda: display_result(result))

def display_result(result):
    result_label.config(text=result)
    recommend_button.config(state="normal")

# Create application window
root = tk.Tk()
root.title("Clothing Recommendation AI")
root.geometry("500x650")


# Main frame
frame = ttk.Frame(root, padding=20)
frame.pack(fill="both", expand=True)


# Heading
title_label = ttk.Label(
    frame,
    text="Clothing Recommendation AI",
    font=("Arial", 17, "bold")
)
title_label.pack(pady=15)

# City input
ttk.Label(frame, text="Enter your city:").pack()

city_entry = ttk.Entry(frame, width=35)
city_entry.pack(pady=5)


# State input
ttk.Label(frame, text="Enter your state:").pack()

state_entry = ttk.Entry(frame, width=35)
state_entry.pack(pady=5)


# Recommendation button
recommend_button = ttk.Button(
    frame,
    text="Get Clothing Recommendation",
    command=get_recommendation
)
recommend_button.pack(pady=20)


# Result display
result_label = ttk.Label(
    frame,
    text="Your recommendation will appear here.",
    font=("Arial", 11),
    justify="center",
    wraplength=380
)
result_label.pack(pady=15)


# Start GUI
root.mainloop()
