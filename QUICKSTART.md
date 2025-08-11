# Quick Start Guide - FRED Macro Dashboard MVP

Get up and running with the FRED Macro Dashboard in 5 minutes!

## 🚀 Quick Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Get FRED API Key
- Go to [FRED API Key Request](https://fred.stlouisfed.org/docs/api/api_key.html)
- Request a free API key
- Copy the key to your clipboard

### 3. Configure Environment
Create a `.env` file in the project root:
```bash
# .env
FRED_API_KEY=your_actual_api_key_here
```

### 4. Test the System
```bash
python test_system.py
```

### 5. Run the Dashboard
```bash
python src/main.py
```

## 📊 What You'll See

The dashboard will:
- Fetch current economic data for 6 indicators
- Generate risk signals based on historical thresholds
- Classify the current risk regime (Risk-On/Neutral/Risk-Off)
- Create professional charts with recession shading
- Save results to the `out/` directory

## 🧪 Test Historical Performance

### Test June 2007 (Pre-Financial Crisis)
```bash
python src/main.py --asof 2007-06-30
```

### Run Full Historical Backtest
```bash
python src/main.py --walkforward
```

## 📁 Output Structure

```
out/
├── charts/           # Individual indicator plots
├── data/            # CSV exports of signals
└── eval/            # Performance metrics (if testing)
```

## 🔧 Customization

### Add New Indicators
Edit `src/config.py`:
```python
FRED_SERIES = {
    'new_indicator': {
        'series_ids': ['SERIES_ID'],
        'description': 'Description',
        'frequency': 'monthly',
        'threshold': 0.0,
        'persistence_months': 1,
        'category': 'Category'
    }
}
```

### Adjust Risk Thresholds
```python
REGIME_THRESHOLDS = {
    'neutral_min': 2,      # Score >= 2 for Neutral
    'risk_off_min': 3,     # Score >= 3 for Risk-Off
    'persistence_months': 2,
    'cooloff_months': 3
}
```

## 🚨 Troubleshooting

### Common Issues

1. **"FRED_API_KEY required"**
   - Check your `.env` file exists
   - Verify the API key is correct

2. **"Module not found"**
   - Run `pip install -r requirements.txt`
   - Check Python version (3.10+ required)

3. **"Too many requests"**
   - FRED has rate limits
   - Wait a few minutes and retry

### Get Help

- Run `python test_system.py` to diagnose issues
- Check the full [README.md](README.md) for detailed documentation
- Review error messages for specific guidance

## 🎯 Next Steps

1. **Explore the Data**: Check the generated charts and CSV files
2. **Test Historical Scenarios**: Try different dates with `--asof`
3. **Customize Indicators**: Add your own economic series
4. **Analyze Performance**: Run walk-forward backtests
5. **Integrate with Trading**: Use signals for tactical allocation

## 📚 Learn More

- **Full Documentation**: [README.md](README.md)
- **Configuration**: [src/config.py](src/config.py)
- **API Reference**: See docstrings in each module
- **Examples**: Check the CLI help with `python src/main.py --help`

---

**Ready to monitor economic risk?** Run `python src/main.py` and start exploring! 