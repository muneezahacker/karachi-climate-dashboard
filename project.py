import os
import pandas as pd

FILE = "karachi_weather.csv"
URL = ("https://archive-api.open-meteo.com/v1/archive?latitude=24.86&longitude=67.01"
       "&start_date=2000-01-01&end_date=2025-12-31"
       "&daily=temperature_2m_max,temperature_2m_mean,apparent_temperature_max,"
       "relative_humidity_2m_mean,precipitation_sum"
       "&timezone=Asia%2FKarachi&format=csv")
COLUMNS = ["date", "max_temp", "avg_temp", "feels_like", "humidity", "rain"]


def load_data():
    """Download the data once, then reuse the saved file."""
    if not os.path.exists(FILE):
        print("Downloading data...")
        raw = pd.read_csv(URL, skiprows=3)   # first 3 lines are location info
        raw.columns = COLUMNS
        raw.to_csv(FILE, index=False)

    df = pd.read_csv(FILE, parse_dates=["date"])
    df = df.dropna()                         # remove days with missing values
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    return df


def show_bars(series, unit):
    """Print a simple text chart."""
    biggest = series.max()
    for label, value in series.items():
        length = int(value / biggest * 40) if biggest > 0 else 0
        print(f"{label:>6} | {'#' * length} {value:.1f} {unit}")


def yearly_temperature(df):
    yearly = df.groupby("year")["avg_temp"].mean()
    print("\nAverage temperature per year")
    show_bars(yearly, "C")
    change = yearly.tail(5).mean() - yearly.head(5).mean()
    print(f"\nLast 5 years minus first 5 years: {change:+.2f} C")


def hot_days(df):
    hot = df["feels_like"] >= 40
    print("\nDays per year that felt like 40 C or more")
    show_bars(hot.groupby(df["year"]).sum(), "days")


def monthly_summary(df):
    temp = df.groupby("month")["max_temp"].mean()
    rain = df.groupby(["year", "month"])["rain"].sum().groupby("month").mean()
    print("\nAverage daily maximum temperature by month (1 = January)")
    show_bars(temp, "C")
    print("\nAverage total rain by month")
    show_bars(rain, "mm")
    print(f"\nHottest month: {temp.idxmax()}, rainiest month: {rain.idxmax()}")


def humidity_effect(df):
    extra = (df["feels_like"] - df["max_temp"]).groupby(df["month"]).mean()
    print("\nFeels-like minus actual maximum temperature, by month")
    print(extra.round(1).to_string())
    print("A positive number means it felt hotter than the actual temperature.")


def birthday_weather(df):
    text = input("\nEnter date of birth (YYYY-MM-DD): ")
    date = pd.to_datetime(text, format="%Y-%m-%d", errors="coerce")
    day = df[df["date"] == date]
    if day.empty:
        print("No data. Use a date from 2000 to 2025 in YYYY-MM-DD format.")
        return
    row = day.iloc[0]
    print(f"Max temperature: {row['max_temp']} C")
    print(f"Felt like:       {row['feels_like']} C")
    print(f"Humidity:        {row['humidity']} %")
    print(f"Rain:            {row['rain']} mm")


def main():
    df = load_data()
    options = {"1": yearly_temperature, "2": hot_days, "3": monthly_summary,
               "4": humidity_effect, "5": birthday_weather}
    while True:
        print("\n--- Is Karachi getting hotter? ---")
        print("1. Yearly temperature\n2. Very hot days\n3. Monthly summary")
        print("4. Humidity effect\n5. Birthday weather\n0. Exit")
        choice = input("Choose: ").strip()
        if choice == "0":
            break
        if choice in options:
            options[choice](df)
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()
