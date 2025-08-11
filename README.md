# FRED Macro Dashboard MVP

A comprehensive, modular Python system for monitoring macroeconomic risk using FRED (Federal Reserve Economic Data) indicators. This MVP provides real-time economic risk assessment, historical backtesting, and comprehensive evaluation capabilities.

## 🎯 Overview

The FRED Macro Dashboard MVP is designed to:

- **Monitor 6 key macroeconomic indicators** covering market, labor, production, credit stress, and composite measures
- **Generate binary risk signals** based on historically relevant thresholds and persistence rules
- **Classify risk regimes** (Risk-On, Neutral, Risk-Off) for tactical decision-making
- **Provide historical evaluation** through as-of snapshots and walk-forward backtesting
- **Create professional visualizations** with recession shading and signal markers
- **Maintain modular architecture** for easy expansion and customization

## 📊 Core Indicators

| Category | FRED ID(s) | Description | Signal Threshold |
|----------|-------------|-------------|------------------|
| **Market** | DGS10, DGS2 | 10Y & 2Y Treasury yields spread | Spread ≤ 0% for ≥ 2 consecutive months |
| **Labor** | UNRATE | Unemployment rate - Sahm Rule | 3-mo avg – 12-mo low ≥ 0.5 pp |
| **Labor** | ICSA | Initial jobless claims trend | 13-wk MA ≥ 52-wk MA for ≥ 4 weeks |
| **Production** | INDPRO | Industrial Production YoY | YoY % change ≤ 0% for ≥ 2 months |
| **Credit Stress** | BAA, AAA | Corporate bond credit spread | Spread ≥ 2.0 pp for ≥ 1 month |
| **Composite** | USSLIND | Leading Economic Index YoY | YoY % change ≤ –3% |

## 🏗️ Architecture

```
FRED/
├── src/
│   ├── config.py          # Configuration and FRED series definitions
│   ├── data_fred.py       # FRED API data retrieval and frequency conversion
│   ├── data_stocks.py     # Yahoo Finance integration (modular expansion)
│   ├── transforms.py      # Data transformations and derived indicators
│   ├── signals.py         # Signal generation and regime classification
│   ├── visuals.py         # Chart creation with recession shading
│   ├── testing.py         # Historical evaluation and backtesting
│   ├── eval.py            # Performance metrics and evaluation
│   └── main.py            # Main orchestration script
├── out/                   # Output directory for charts and data
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## 🚀 Installation

### Prerequisites

- Python 3.10 or higher
- FRED API key (free from [FRED](https://fred.stlouisfed.org/docs/api/api_key.html))

### Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd FRED
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up your FRED API key:**
   
   Create a `.env` file in the project root:
   ```bash
   # .env
   FRED_API_KEY=your_fred_api_key_here
   ```
   
   Or set as environment variable:
   ```bash
   export FRED_API_KEY=your_fred_api_key_here
   ```

## 📖 Usage

### Basic Dashboard

Run the current macro dashboard with latest available data:

```bash
python src/main.py
```

This will:
- Fetch current data for all 6 indicators
- Generate signals and classify risk regime
- Create visualizations with recession shading
- Save results to `out/` directory

### Historical Testing

#### As-of Snapshot

Simulate what the dashboard would have shown on a specific date:

```bash
# Test June 2007 (pre-financial crisis)
python src/main.py --asof 2007-06-30

# Custom horizon (default is 9 months)
python src/main.py --asof 2007-06-30 --horizon 12
```

#### Walk-Forward Backtest

Run continuous historical evaluation:

```bash
# Full historical backtest
python src/main.py --walkforward

# Custom date range
python src/main.py --walkforward --start 1985-01-01 --end 2020-12-31

# Custom horizon
python src/main.py --walkforward --horizon 6
```

## 📈 Outputs

### Terminal Output

The dashboard provides real-time status updates:

```
============================================================
CURRENT MACRO DASHBOARD STATUS
============================================================
Latest data: 2024-01-31

INDICATOR STATUS:
----------------------------------------
Yield Curve Spread: -0.45% (TRIGGERED)
Sahm Rule: Not Triggered
Jobless Claims Trend: Not Triggered
Industrial Production YoY: -1.2% (TRIGGERED)
Credit Spread: 2.4 pp (TRIGGERED)
LEI YoY: -4.5% (TRIGGERED)
----------------------------------------
Total Score: 4 / 6
Regime: Risk-Off
Risk Level: Elevated Risk
============================================================
```

### Generated Files

- **Charts**: `out/charts/` - Individual indicator plots with recession shading
- **Data**: `out/data/` - CSV exports of signals and historical data
- **Evaluation**: `out/eval/` - Performance metrics and evaluation results

## 🔧 Configuration

### FRED Series

Modify `src/config.py` to add/remove indicators:

```python
FRED_SERIES = {
    'new_indicator': {
        'series_ids': ['SERIES_ID'],
        'description': 'Description of indicator',
        'frequency': 'monthly',  # daily, weekly, or monthly
        'threshold': 0.0,
        'persistence_months': 1,
        'category': 'Category'
    }
}
```

### Signal Thresholds

Adjust risk regime classification:

```python
REGIME_THRESHOLDS = {
    'neutral_min': 2,           # Score >= 2 for Neutral
    'risk_off_min': 3,          # Score >= 3 for Risk-Off
    'persistence_months': 2,    # Regime persistence requirement
    'cooloff_months': 3         # Cool-off period
}
```

## 📊 Performance Metrics

The evaluation system provides comprehensive metrics:

- **Signal Performance**: Precision, Recall, F1 Score, False Alert Rate
- **Lead Time Analysis**: Average months between signal and recession
- **Regime Stability**: Duration and change frequency analysis
- **Score Distribution**: Statistical analysis of risk scores

## 🔄 Release Lag Rules

The MVP implements simplified release lag rules:

- **Monthly series**: Available through prior month
- **Weekly series**: Include weeks ≤ as_of, then monthly-average
- **Daily series**: Monthly average up to appropriate month

*Future upgrade: ALFRED vintages for true real-time data availability*

## 🧪 Testing

### Unit Tests

Run the test suite:

```bash
python -m pytest tests/
```

### Integration Tests

Test the full pipeline:

```bash
# Test data retrieval
python -c "from src.data_fred import FREDDataFetcher; f = FREDDataFetcher(); print('FRED connection successful')"

# Test signal generation
python -c "from src.signals import SignalGenerator; s = SignalGenerator(); print('Signal generator initialized')"
```

## 🚧 Troubleshooting

### Common Issues

1. **FRED API Key Error**
   ```
   ERROR: FRED_API_KEY environment variable is required.
   ```
   **Solution**: Set your FRED API key in `.env` file or environment variables

2. **Data Fetching Errors**
   ```
   Error fetching yield_curve: HTTP Error 429: Too Many Requests
   ```
   **Solution**: FRED has rate limits. Wait a few minutes and retry

3. **Missing Dependencies**
   ```
   ModuleNotFoundError: No module named 'fredapi'
   ```
   **Solution**: Install requirements: `pip install -r requirements.txt`

### Debug Mode

Enable verbose logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🔮 Future Enhancements

- **ALFRED Integration**: True real-time data with vintage handling
- **Probability Calibration**: Score-to-probability mapping
- **Portfolio Mapping**: Tactical allocation recommendations
- **Real-time Alerts**: Email/SMS notifications for regime changes
- **Web Dashboard**: Interactive web interface
- **Additional Indicators**: Expand beyond 6 core indicators

## 📚 API Reference

### Core Classes

- `FREDDataFetcher`: FRED API data retrieval and frequency conversion
- `DataTransformer`: Transform raw series into derived indicators
- `SignalGenerator`: Generate binary signals and classify regimes
- `MacroVisualizer`: Create charts with recession shading
- `MacroDashboardTester`: Historical evaluation and backtesting
- `DashboardEvaluator`: Performance metrics and evaluation

### Key Methods

```python
# Fetch indicator data
fetcher = FREDDataFetcher()
data = fetcher.fetch_indicator_data('yield_curve')

# Generate signals
generator = SignalGenerator()
signals = generator.generate_all_signals(data)

# Create visualizations
visualizer = MacroVisualizer()
plots = visualizer.create_all_plots(signals, recession_data)

# Run historical testing
tester = MacroDashboardTester()
results = tester.run_as_of_snapshot('2007-06-30')
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -am 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **FRED**: Federal Reserve Economic Data for economic indicators
- **NBER**: National Bureau of Economic Research for recession data
- **Yahoo Finance**: Stock market data integration
- **Open Source Community**: Python ecosystem contributors

## 📞 Support

For questions, issues, or contributions:

- Create an issue on GitHub
- Check the troubleshooting section above
- Review the configuration examples

---

**Note**: This MVP is designed for educational and research purposes. It is not intended as financial advice. Always consult with qualified professionals for investment decisions. 