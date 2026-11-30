
import numpy as np
import pandas as pd


def prepare_daily_prices(df):
    """
    Calculate one average price for each observation date.

    Use this after filtering to one commodity. For meaningful comparisons,
    also select a market and ensure the observations use the same unit.
    """
    if df.empty:
        return pd.Series(dtype="float64")

    working = df.copy()
    working["date"] = pd.to_datetime(working["observed_at"]).dt.normalize()

    daily_prices = (
        working.groupby("date")["price"]
        .mean()
        .sort_index()
    )

    return daily_prices


def calculate_moving_average(df, window=7):
    """Calculate a moving average over the last seven observation dates."""
    daily = prepare_daily_prices(df)

    if daily.empty:
        return []

    moving_average = daily.rolling(
        window=window,
        min_periods=3
    ).mean()

    results = []

    for date, average in moving_average.items():
        if pd.notna(average):
            results.append({
                "date": date.strftime("%Y-%m-%d"),
                "moving_average": round(float(average), 2),
            })

    return results


def calculate_price_volatility(df):
    """Measure how much daily average prices vary."""
    daily = prepare_daily_prices(df)

    if len(daily) < 2:
        return None

    average = float(daily.mean())
    standard_deviation = float(daily.std())

    if average == 0:
        percentage = None
    else:
        percentage = (standard_deviation / average) * 100

    return {
        "average_price": round(average, 2),
        "standard_deviation": round(standard_deviation, 2),
        "volatility_percentage": (
            round(percentage, 2) if percentage is not None else None
        ),
    }


def calculate_weekly_price_change(df):
    """Compare the latest daily average with an earlier observation."""
    daily = prepare_daily_prices(df)

    if len(daily) < 2:
        return None

    latest_date = daily.index[-1]
    latest_price = float(daily.iloc[-1])

    target_date = latest_date - pd.Timedelta(days=7)
    earlier_prices = daily[daily.index <= target_date]

    if earlier_prices.empty:
        return None

    earlier_price = float(earlier_prices.iloc[-1])

    if earlier_price == 0:
        return None

    change = latest_price - earlier_price
    percentage = (change / earlier_price) * 100

    return {
        "latest_date": latest_date.strftime("%Y-%m-%d"),
        "latest_price": round(latest_price, 2),
        "earlier_price": round(earlier_price, 2),
        "change": round(change, 2),
        "percentage_change": round(percentage, 2),
    }


def forecast_prices(df, days_ahead=7):
    """
    Make a simple linear-trend forecast.

    Requires at least seven distinct observation dates.
    This is experimental and should not be treated as a guaranteed price.
    """
    daily = prepare_daily_prices(df)

    if len(daily) < 7:
        return []

    first_date = daily.index[0]

    # Use actual elapsed calendar days as the x-axis.
    x_values = np.array([
        (date - first_date).days for date in daily.index
    ], dtype=float)

    y_values = daily.to_numpy(dtype=float)

    slope, intercept = np.polyfit(x_values, y_values, 1)

    latest_date = daily.index[-1]
    forecast = []

    for day in range(1, days_ahead + 1):
        future_date = latest_date + pd.Timedelta(days=day)
        elapsed_days = (future_date - first_date).days

        predicted_price = slope * elapsed_days + intercept

        forecast.append({
            "date": future_date.strftime("%Y-%m-%d"),
            "predicted_price": round(max(0, float(predicted_price)), 2),
        })

    return forecast


def generate_advanced_report(df):
    """Collect all advanced analysis results in one dictionary."""
    return {
        "moving_averages": calculate_moving_average(df),
        "volatility": calculate_price_volatility(df),
        "weekly_change": calculate_weekly_price_change(df),
        "forecast": forecast_prices(df),
    }
