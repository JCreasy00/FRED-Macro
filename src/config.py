"""
Configuration file for FRED Macro Dashboard MVP.

This module contains all configuration parameters including:
- FRED API series IDs for the six core indicators
- Signal thresholds and persistence rules
- Testing parameters for historical evaluation
- Regime classification thresholds
"""

import os
from typing import Dict, List, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# FRED API Configuration
FRED_API_KEY = os.getenv('FRED_API_KEY')
if not FRED_API_KEY:
    raise ValueError("FRED_API_KEY environment variable is required. Please set it in your .env file.")

# Core FRED Series for the six indicators
FRED_SERIES = {
    # Market: Yield curve spread (DGS10 - DGS2)
    'yield_curve': {
        'series_ids': ['DGS10', 'DGS2'],
        'description': '10Y & 2Y Treasury yields spread',
        'frequency': 'daily',
        'threshold': 0.0,  # Spread ≤ 0%
        'persistence_months': 2,  # Must persist for 2 consecutive months
        'category': 'Market'
    },
    
    # Labor: Sahm Rule (UNRATE)
    'sahm_rule': {
        'series_ids': ['UNRATE'],
        'description': 'Unemployment rate - Sahm Rule',
        'frequency': 'monthly',
        'threshold': 0.5,  # 3-mo avg - 12-mo low ≥ 0.5 pp
        'persistence_months': 1,  # Immediate trigger
        'category': 'Labor'
    },
    
    # Labor: Jobless Claims Trend (ICSA)
    'jobless_claims': {
        'series_ids': ['ICSA'],
        'description': 'Initial jobless claims trend',
        'frequency': 'weekly',
        'threshold': 0,  # 13-wk MA ≥ 52-wk MA
        'persistence_weeks': 4,  # Must persist for 4 weeks
        'category': 'Labor'
    },
    
    # Production: Industrial Production (INDPRO)
    'industrial_production': {
        'series_ids': ['INDPRO'],
        'description': 'Industrial Production Index YoY',
        'frequency': 'monthly',
        'threshold': 0.0,  # YoY % change ≤ 0%
        'persistence_months': 2,  # Must persist for 2 consecutive months
        'category': 'Production'
    },
    
    # Credit Stress: Corporate Bond Spread (BAA - AAA)
    'credit_spread': {
        'series_ids': ['BAA', 'AAA'],
        'description': 'Moody\'s Baa & Aaa corporate bond spread',
        'frequency': 'daily',
        'threshold': 2.0,  # Spread ≥ 2.0 pp
        'persistence_months': 1,  # Must persist for 1 month
        'category': 'Credit Stress'
    },
    
    # Composite: Leading Economic Index (USSLIND)
    'leading_index': {
        'series_ids': ['USSLIND'],
        'description': 'Leading Economic Index YoY',
        'frequency': 'monthly',
        'threshold': -3.0,  # YoY % change ≤ -3%
        'persistence_months': 1,  # Immediate trigger
        'category': 'Composite'
    }
}

# Recession data series
RECESSION_SERIES = 'USREC'

# Regime classification thresholds
REGIME_THRESHOLDS = {
    'neutral_min': 2,           # Score >= 2 for Neutral regime
    'risk_off_min': 3,          # Score >= 3 for Risk-Off regime
    'persistence_months': 2,    # Must persist for 2 months to confirm regime
    'cooloff_months': 3         # Cool-off period before regime change
}

# Testing configuration
WALKFORWARD = {
    'start': '1985-01-01',
    'end': '2025-07-31',
    'horizon_months': 9
}

AS_OF_DEFAULT = {
    'as_of': '2007-06-30',
    'horizon_months': 9
}

# Release lag rules documentation
RELEASE_LAG_RULES = """
MVP Release Lag Rules (simplified):
- Monthly series: allow values through the prior month
- Weekly series: include weeks whose reference dates are <= as_of, then monthly-average
- Daily series: monthly average up to current month if as_of is end-month; else up to last completed month

Future upgrade: Use ALFRED vintages for true real-time data availability.
"""

# Data frequency conversion rules
FREQUENCY_RULES = {
    'daily': 'monthly_average',
    'weekly': 'monthly_average', 
    'monthly': 'as_is'
}

# Output directories
OUTPUT_DIRS = ['out', 'out/charts', 'out/data'] 