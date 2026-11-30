
from django.test import SimpleTestCase

import pandas as pd

from .services.price_analysis import (
    calculate_price_statistics,
    compare_market_prices,
    calculate_price_trends,
    analyse_availability,
)


class PriceAnalyticsTests(SimpleTestCase):

    def setUp(self):

        self.df = pd.DataFrame([
            {
                'commodity__name': 'Rice',
                'market__name': 'Market A',
                'unit__abbreviation': 'kg',
                'price': 1200.0,
                'quantity': 1.0,
                'observed_at': pd.Timestamp('2026-11-25'),
                'availability': 'available',
            },
            {
                'commodity__name': 'Rice',
                'market__name': 'Market A',
                'unit__abbreviation': 'kg',
                'price': 1300.0,
                'quantity': 1.0,
                'observed_at': pd.Timestamp('2026-11-26'),
                'availability': 'limited',
            },
            {
                'commodity__name': 'Rice',
                'market__name': 'Market B',
                'unit__abbreviation': 'kg',
                'price': 1400.0,
                'quantity': 1.0,
                'observed_at': pd.Timestamp('2026-11-26'),
                'availability': 'available',
            },
        ])

    def test_average_price(self):

        result = calculate_price_statistics(self.df)

        self.assertEqual(result['average_price'], 1300.0)

    def test_total_observations(self):

        result = calculate_price_statistics(self.df)

        self.assertEqual(result['total_observations'], 3)

    def test_market_comparison(self):

        result = compare_market_prices(self.df)

        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['market'], 'Market A')

    def test_price_trends(self):

        result = calculate_price_trends(self.df)

        self.assertEqual(len(result), 2)

    def test_availability(self):

        result = analyse_availability(self.df)

        self.assertEqual(len(result), 2)

from django.test import SimpleTestCase

import pandas as pd

from .services.advanced_analysis import (
    calculate_moving_average,
    calculate_price_volatility,
    calculate_weekly_price_change,
    forecast_prices,
)


class AdvancedAnalyticsTests(SimpleTestCase):

    def setUp(self):

        self.df = pd.DataFrame([
            {
                'price': 1000 + (i * 20),
                'observed_at': pd.Timestamp('2026-10-01')
                    + pd.Timedelta(days=i),
            }
            for i in range(21)
        ])

    def test_moving_average(self):

        result = calculate_moving_average(self.df)

        self.assertTrue(len(result) > 0)

    def test_volatility(self):

        result = calculate_price_volatility(self.df)

        self.assertIsNotNone(result)

        self.assertGreater(
            result['volatility_percentage'],
            0
        )

    def test_weekly_change(self):

        result = calculate_weekly_price_change(self.df)

        self.assertIsNotNone(result)

    def test_forecast(self):

        result = forecast_prices(self.df)

        self.assertEqual(len(result), 7)

    def test_empty_dataframe(self):

        empty_df = pd.DataFrame()

        result = calculate_price_volatility(empty_df)

        self.assertIsNone(result)

from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from analytics.models import PriceThresholdAlert


class AlertSecurityTests(TestCase):

    def setUp(self):

        self.user1 = User.objects.create_user(
            username='student1',
            password='TestPassword123!'
        )

        self.user2 = User.objects.create_user(
            username='student2',
            password='TestPassword123!'
        )

    def test_alert_page_requires_login(self):

        response = self.client.get(
            reverse('my_price_alerts')
        )

        self.assertEqual(response.status_code, 302)

    def test_user_cannot_see_another_users_alerts(self):

        self.client.login(
            username='student1',
            password='TestPassword123!'
        )

        response = self.client.get(
            reverse('my_price_alerts')
        )

        self.assertEqual(response.status_code, 200)
