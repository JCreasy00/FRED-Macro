"""
FRED Data Retrieval Module for Macro Dashboard MVP.

This module handles all interactions with the FRED API including:
- Fetching economic indicator series
- Converting data to common monthly frequency
- Handling different data frequencies (daily, weekly, monthly)
- Applying release lag rules for historical testing
"""

import pandas as pd
import numpy as np
from fredapi import Fred
from typing import Dict, List, Optional, Tuple, Union
from datetime import datetime, date
import warnings

import config

class FREDDataFetcher:
    """
    Handles FRED API data retrieval and frequency conversion.
    
    This class manages the connection to FRED API and provides methods
    to fetch series data with proper frequency alignment and release lag handling.
    """
    
    def __init__(self, api_key: str = None):
        """
        Initialize FRED API connection.
        
        Args:
            api_key: FRED API key. If None, uses config.FRED_API_KEY
        """
        self.api_key = api_key or config.FRED_API_KEY
        if not self.api_key:
            raise ValueError("FRED API key is required")
        
        self.fred = Fred(api_key=self.api_key)
        
    def fetch_series(self, series_id: str, start_date: str = None, end_date: str = None) -> pd.Series:
        """
        Fetch a single FRED series.
        
        Args:
            series_id: FRED series identifier
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            pandas Series with datetime index and series values
        """
        try:
            series = self.fred.get_series(series_id, start=start_date, end=end_date)
            if series.empty:
                warnings.warn(f"Series {series_id} returned empty data")
                return pd.Series(dtype=float)
            
            # Ensure proper datetime index
            if not isinstance(series.index, pd.DatetimeIndex):
                series.index = pd.to_datetime(series.index)
            
            return series
            
        except Exception as e:
            warnings.warn(f"Error fetching series {series_id}: {str(e)}")
            return pd.Series(dtype=float)
    
    def fetch_multiple_series(self, series_ids: List[str], start_date: str = None, 
                             end_date: str = None) -> pd.DataFrame:
        """
        Fetch multiple FRED series and combine into a DataFrame.
        
        Args:
            series_ids: List of FRED series identifiers
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            pandas DataFrame with datetime index and series as columns
        """
        series_dict = {}
        
        for series_id in series_ids:
            series = self.fetch_series(series_id, start_date, end_date)
            if not series.empty:
                series_dict[series_id] = series
        
        if not series_dict:
            return pd.DataFrame()
        
        # Combine all series
        df = pd.DataFrame(series_dict)
        
        # Forward fill missing values (common in FRED data)
        df = df.fillna(method='ffill')
        
        return df
    
    def apply_release_lag(self, df: pd.DataFrame, as_of_date: str, 
                          frequency: str) -> pd.DataFrame:
        """
        Apply release lag rules to simulate data availability at a given date.
        
        This implements the MVP release lag rules:
        - Monthly series: allow values through the prior month
        - Weekly series: include weeks <= as_of, then monthly-average
        - Daily series: monthly average up to appropriate month
        
        Args:
            df: DataFrame with datetime index
            as_of_date: Date string in YYYY-MM-DD format
            frequency: Original frequency ('daily', 'weekly', 'monthly')
            
        Returns:
            DataFrame truncated to data available as of the specified date
        """
        as_of = pd.to_datetime(as_of_date)
        
        if frequency == 'monthly':
            # Monthly series: allow values through the prior month
            # If as_of is end of month, use previous month; else use month before
            if as_of.day >= 25:  # Approximate end of month
                cutoff_date = as_of.replace(day=1) - pd.DateOffset(months=1)
            else:
                cutoff_date = as_of.replace(day=1) - pd.DateOffset(months=2)
            
            return df[df.index <= cutoff_date]
            
        elif frequency == 'weekly':
            # Weekly series: include weeks <= as_of, then monthly-average
            # For MVP, we'll truncate to weeks ending <= as_of
            cutoff_date = as_of - pd.Timedelta(days=as_of.weekday() + 1)  # End of week
            return df[df.index <= cutoff_date]
            
        elif frequency == 'daily':
            # Daily series: monthly average up to appropriate month
            if as_of.day >= 25:  # End of month
                cutoff_date = as_of.replace(day=1)
            else:
                cutoff_date = as_of.replace(day=1) - pd.DateOffset(months=1)
            
            return df[df.index <= cutoff_date]
        
        return df
    
    def convert_to_monthly(self, df: pd.DataFrame, frequency: str) -> pd.DataFrame:
        """
        Convert data to monthly frequency based on original frequency.
        
        Args:
            df: DataFrame with datetime index
            frequency: Original frequency ('daily', 'weekly', 'monthly')
            
        Returns:
            DataFrame resampled to monthly frequency
        """
        if frequency == 'monthly':
            return df
            
        elif frequency == 'weekly':
            # Weekly to monthly: average within each month
            return df.resample('M').mean()
            
        elif frequency == 'daily':
            # Daily to monthly: average within each month
            return df.resample('M').mean()
        
        return df
    
    def fetch_indicator_data(self, indicator_name: str, start_date: str = None, 
                            end_date: str = None, as_of_date: str = None) -> pd.DataFrame:
        """
        Fetch data for a specific indicator with proper frequency conversion.
        
        Args:
            indicator_name: Name of the indicator from config.FRED_SERIES
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            as_of_date: Date for release lag simulation (for testing)
            
        Returns:
            DataFrame with monthly frequency data for the indicator
        """
        if indicator_name not in config.FRED_SERIES:
            raise ValueError(f"Unknown indicator: {indicator_name}")
        
        indicator_config = config.FRED_SERIES[indicator_name]
        series_ids = indicator_config['series_ids']
        frequency = indicator_config['frequency']
        
        # Fetch raw data
        df = self.fetch_multiple_series(series_ids, start_date, end_date)
        
        if df.empty:
            return pd.DataFrame()
        
        # Apply release lag if testing mode
        if as_of_date:
            df = self.apply_release_lag(df, as_of_date, frequency)
        
        # Convert to monthly frequency
        df = self.convert_to_monthly(df, frequency)
        
        return df
    
    def fetch_recession_data(self, start_date: str = None, end_date: str = None) -> pd.Series:
        """
        Fetch NBER recession data (USREC series).
        
        Args:
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            pandas Series with recession periods (1 = recession, 0 = expansion)
        """
        return self.fetch_series(config.RECESSION_SERIES, start_date, end_date)
    
    def get_series_info(self, series_id: str) -> Dict:
        """
        Get metadata information for a FRED series.
        
        Args:
            series_id: FRED series identifier
            
        Returns:
            Dictionary with series metadata
        """
        try:
            info = self.fred.get_series_info(series_id)
            return {
                'title': info.title,
                'frequency': info.frequency,
                'units': info.units,
                'seasonal_adjustment': info.seasonal_adjustment,
                'last_updated': info.last_updated
            }
        except Exception as e:
            warnings.warn(f"Error fetching info for series {series_id}: {str(e)}")
            return {} 