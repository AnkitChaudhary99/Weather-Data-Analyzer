import requests
import pandas as pd
import datetime
import sys

def get_coordinates(city_name):
    print(f"Searching for coordinates for {city_name}...")
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()
    
    if "results" in data and len(data["results"]) > 0:
        result = data["results"][0]
        return result["latitude"], result["longitude"], result["name"], result.get("country", "")
    else:
        return None, None, None, None

def main():
    city_input = input("Enter the name of the city you want to analyze weather for: ")
    lat, lon, city_name, country = get_coordinates(city_input)
    
    if not lat or not lon:
        print(f"Error: Could not find coordinates for '{city_input}'. Please try another city.")
        sys.exit(1)
        
    print(f"Found {city_name}, {country} (Lat: {lat}, Lon: {lon})")
    
    # Open-Meteo Historical API endpoint
    url = "https://archive-api.open-meteo.com/v1/archive"

    end_date = datetime.date.today() - datetime.timedelta(days=5)
    start_date = end_date - datetime.timedelta(days=365 * 2)

    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date.strftime("%Y-%m-%d"),
        "end_date": end_date.strftime("%Y-%m-%d"),
        "daily": ["temperature_2m_max", "temperature_2m_min", "precipitation_sum", "rain_sum"],
        "timezone": "auto"
    }

    print(f"Fetching historical weather data for {city_name} from {start_date} to {end_date}...")

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if 'daily' in data:
            daily_data = data['daily']
            df = pd.DataFrame(daily_data)
            
            # Add city name for use in notebook
            df['city'] = city_name
            
            output_file = "weather_data.csv"
            df.to_csv(output_file, index=False)
            print(f"Successfully saved data to {output_file}")
            print(f"Total rows fetched: {len(df)}")
        else:
            print("Error: 'daily' data not found in the response.")

    except requests.exceptions.RequestException as e:
        print(f"An error occurred while fetching the data: {e}")

if __name__ == "__main__":
    main()
