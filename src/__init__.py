"""
FRED Macro Dashboard MVP Package

A comprehensive Python system for monitoring macroeconomic risk using FRED indicators.
"""

__version__ = "1.0.0"
__author__ = "FRED Macro Dashboard Team"
__description__ = "Economic Risk Monitoring System using FRED Data"

# Import main components for easy access
from config import FRED_API_KEY, FRED_SERIES, RECESSION_SERIES
from data_fred import FREDDataFetcher
from transforms import DataTransformer
from signals import SignalGenerator
from visuals import MacroVisualizer
from testing import MacroDashboardTester
from eval import DashboardEvaluator

__all__ = [
    'FRED_API_KEY',
    'FRED_SERIES', 
    'RECESSION_SERIES',
    'FREDDataFetcher',
    'DataTransformer',
    'SignalGenerator',
    'MacroVisualizer',
    'MacroDashboardTester',
    'DashboardEvaluator'
] 