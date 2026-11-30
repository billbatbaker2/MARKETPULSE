
import pandas as pd
import numpy as np

from core.models import PriceObservation


def get_approved_price_data(
    commodity_id=None,
    market_id=None,
    days=30
):
    """
    Retrieve approved price observations
    from the database.
    """

    observations = PriceObservation.objects.filter(
        verification_status='approved'
    ).select_related(
        'commodity',
        'market',
        'unit'
    )

    if commodity_id:
        observations = observations.filter(
            commodity_id=commodity_id
        )

    if market_id:
        observations = observations.filter(
            market_id=market_id
        )

    records = list(
        observations.values(
            'commodity__name',
            'market__name',
            'unit__abbreviation',
            'price',
            'quantity',
            'observed_at',
            'availability'
        )
    )

    df = pd.DataFrame(records)

    if df.empty:
        return df

    df['price'] = pd.to_numeric(df['price'])
    df['quantity'] = pd.to_numeric(df['quantity'])

    df['observed_at'] = pd.to_datetime(
        df['observed_at']
    )

    return df


def calculate_price_statistics(df):
    """
    Calculate descriptive statistics.
    """

    if df.empty:
        return None

    prices = df['price']

    return {
        'average_price': round(float(prices.mean()), 2),
        'median_price': round(float(prices.median()), 2),
        'minimum_price': round(float(prices.min()), 2),
        'maximum_price': round(float(prices.max()), 2),
        'price_range': round(
            float(prices.max() - prices.min()), 2
        ),
        'total_observations': int(len(prices)),
        'standard_deviation': round(
            float(prices.std()) if len(prices) > 1 else 0,
            2
        )
    }

def compare_market_prices(df):
    """
    Compare prices across different markets.
    """

    if df.empty:
        return []

    grouped = df.groupby('market__name')['price'].agg(
        average_price='mean',
        minimum_price='min',
        maximum_price='max',
        observations='count'
    ).reset_index()

    grouped = grouped.sort_values(
        by='average_price',
        ascending=True
    )

    results = []

    for _, row in grouped.iterrows():

        results.append({
            'market': row['market__name'],
            'average_price': round(
                float(row['average_price']), 2
            ),
            'minimum_price': round(
                float(row['minimum_price']), 2
            ),
            'maximum_price': round(
                float(row['maximum_price']), 2
            ),
            'observations': int(row['observations'])
        })

    return results

def calculate_price_trends(df):
    """
    Analyse average daily price movements.
    """

    if df.empty:
        return []

    daily = df.copy()

    daily['date'] = daily['observed_at'].dt.date

    trends = daily.groupby('date')['price'].mean()

    results = []

    previous_price = None

    for date, price in trends.items():

        price = float(price)

        percentage_change = None

        if previous_price is not None and previous_price != 0:

            percentage_change = (
                (price - previous_price)
                / previous_price
            ) * 100

        results.append({
            'date': str(date),
            'average_price': round(price, 2),
            'percentage_change': (
                round(percentage_change, 2)
                if percentage_change is not None
                else None
            )
        })

        previous_price = price

    return results

def detect_price_anomalies(df):
    """
    Detect unusually high or low prices
    using the IQR method.
    """

    if df.empty or len(df) < 5:
        return []

    anomalies = []

    # Analyse each commodity, market and unit
    # separately to avoid mixing incomparable records.
    groups = df.groupby([
        'commodity__name',
        'market__name',
        'unit__abbreviation'
    ])

    for (commodity, market, unit), group in groups:

        prices = group['price']

        q1 = prices.quantile(0.25)
        q3 = prices.quantile(0.75)

        iqr = q3 - q1

        lower_bound = q1 - (1.5 * iqr)
        upper_bound = q3 + (1.5 * iqr)

        unusual = group[
            (prices < lower_bound) |
            (prices > upper_bound)
        ]

        for _, row in unusual.iterrows():

            anomalies.append({
                'commodity': commodity,
                'market': market,
                'unit': unit,
                'price': float(row['price']),
                'observed_at': str(row['observed_at']),
                'classification': (
                    'Unusually high'
                    if row['price'] > upper_bound
                    else 'Unusually low'
                )
            })

    return anomalies

def analyse_availability(df):
    """
    Calculate commodity availability percentages.
    """

    if df.empty:
        return []

    results = []

    grouped = df.groupby([
        'commodity__name',
        'market__name'
    ])

    for (commodity, market), group in grouped:

        total = len(group)

        counts = group['availability'].value_counts()

        available = int(counts.get('available', 0))
        limited = int(counts.get('limited', 0))
        unavailable = int(counts.get('unavailable', 0))

        results.append({
            'commodity': commodity,
            'market': market,
            'total_observations': total,

            'available_percentage': round(
                available / total * 100, 2
            ),

            'limited_percentage': round(
                limited / total * 100, 2
            ),

            'unavailable_percentage': round(
                unavailable / total * 100, 2
            )
        })

    return results

def generate_market_report(
    commodity_id=None,
    market_id=None
):
    """
    Generate a complete market analytics report.
    """

    df = get_approved_price_data(
        commodity_id=commodity_id,
        market_id=market_id
    )

    if df.empty:
        return {
            'has_data': False,
            'message': 'No approved price observations found.',
            'statistics': None,
            'market_comparison': [],
            'price_trends': [],
            'anomalies': [],
            'availability': []
        }

    return {
        'has_data': True,

        'statistics': calculate_price_statistics(df),

        'market_comparison': compare_market_prices(df),

        'price_trends': calculate_price_trends(df),

        'anomalies': detect_price_anomalies(df),

        'availability': analyse_availability(df)
    }
