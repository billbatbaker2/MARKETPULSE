
import csv

from django.http import HttpResponse

from .price_analysis import generate_market_report


def generate_csv_report(commodity_id=None, market_id=None):

    report = generate_market_report(
        commodity_id=commodity_id,
        market_id=market_id
    )

    response = HttpResponse(
        content_type='text/csv'
    )

    response['Content-Disposition'] = (
        'attachment; filename="marketpulse_report.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        'MARKETPULSE MARKET ANALYSIS REPORT'
    ])

    writer.writerow([])

    writer.writerow([
        'Metric',
        'Value'
    ])

    if not report['has_data']:

        writer.writerow([
            'Status',
            'No approved observations found'
        ])

        return response

    statistics = report['statistics']

    writer.writerow([
        'Average Price (XAF)',
        statistics['average_price']
    ])

    writer.writerow([
        'Median Price (XAF)',
        statistics['median_price']
    ])

    writer.writerow([
        'Minimum Price (XAF)',
        statistics['minimum_price']
    ])

    writer.writerow([
        'Maximum Price (XAF)',
        statistics['maximum_price']
    ])

    writer.writerow([
        'Total Observations',
        statistics['total_observations']
    ])

    writer.writerow([])

    writer.writerow([
        'MARKET COMPARISON'
    ])

    writer.writerow([
        'Market',
        'Average Price',
        'Minimum Price',
        'Maximum Price',
        'Observations'
    ])

    for item in report['market_comparison']:

        writer.writerow([
            item['market'],
            item['average_price'],
            item['minimum_price'],
            item['maximum_price'],
            item['observations']
        ])

    writer.writerow([])

    writer.writerow([
        'PRICE TRENDS'
    ])

    writer.writerow([
        'Date',
        'Average Price',
        'Percentage Change'
    ])

    for item in report['price_trends']:

        writer.writerow([
            item['date'],
            item['average_price'],
            item['percentage_change']
        ])

    return response

from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from django.http import HttpResponse


def generate_pdf_report(report):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    content = []

    content.append(
        Paragraph(
            '<b>MARKETPULSE</b>',
            styles['Title']
        )
    )

    content.append(
        Paragraph(
            'Food Price and Market Intelligence Report',
            styles['Heading2']
        )
    )

    content.append(
        Paragraph(
            f"Generated: {datetime.now().strftime('%d %B %Y %H:%M')}",
            styles['Normal']
        )
    )

    content.append(Spacer(1, 20))

    if not report['has_data']:

        content.append(
            Paragraph(
                'No approved price observations were found.',
                styles['Normal']
            )
        )

    else:

        stats = report['statistics']

        content.append(
            Paragraph(
                '1. Descriptive Statistics',
                styles['Heading2']
            )
        )

        statistics_data = [
            ['Metric', 'Value'],
            ['Average Price', f"{stats['average_price']:,.2f} XAF"],
            ['Median Price', f"{stats['median_price']:,.2f} XAF"],
            ['Minimum Price', f"{stats['minimum_price']:,.2f} XAF"],
            ['Maximum Price', f"{stats['maximum_price']:,.2f} XAF"],
            ['Price Range', f"{stats['price_range']:,.2f} XAF"],
            ['Observations', str(stats['total_observations'])],
        ]

        statistics_table = Table(
            statistics_data,
            colWidths=[230, 230]
        )

        statistics_table.setStyle(
            TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('PADDING', (0, 0), (-1, -1), 8),
            ])
        )

        content.append(statistics_table)

        content.append(Spacer(1, 20))

        content.append(
            Paragraph(
                '2. Market Price Comparison',
                styles['Heading2']
            )
        )

        market_data = [[
            'Market',
            'Average',
            'Minimum',
            'Maximum'
        ]]

        for item in report['market_comparison']:

            market_data.append([
                item['market'],
                f"{item['average_price']:,.2f}",
                f"{item['minimum_price']:,.2f}",
                f"{item['maximum_price']:,.2f}"
            ])

        market_table = Table(
            market_data,
            repeatRows=1
        )

        market_table.setStyle(
            TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('PADDING', (0, 0), (-1, -1), 6),
            ])
        )

        content.append(market_table)

        content.append(Spacer(1, 20))

        content.append(
            Paragraph(
                '3. Price Trend Analysis',
                styles['Heading2']
            )
        )

        trend_data = [[
            'Date',
            'Average Price',
            'Change (%)'
        ]]

        for item in report['price_trends']:

            change = item['percentage_change']

            trend_data.append([
                item['date'],
                f"{item['average_price']:,.2f}",
                'N/A' if change is None else f"{change:.2f}%"
            ])

        trend_table = Table(
            trend_data,
            repeatRows=1
        )

        trend_table.setStyle(
            TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('PADDING', (0, 0), (-1, -1), 6),
            ])
        )

        content.append(trend_table)

        content.append(Spacer(1, 20))

        content.append(
            Paragraph(
                'Note: This report is based on approved '
                'observations available in MARKETPULSE. '
                'Results depend on the quantity, quality, '
                'units and period of submitted observations.',
                styles['Italic']
            )
        )

    document.build(content)

    pdf = buffer.getvalue()

    buffer.close()

    response = HttpResponse(
        pdf,
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        'attachment; filename="marketpulse_report.pdf"'
    )

    return response
