"""
Data Transformation Module for Macro Dashboard MVP.

This module contains functions to transform raw FRED series data into the derived
indicators needed for signal generation, including:
- Yield curve spreads
- Year-over-year percentage changes
- Moving averages
- Credit spreads
- Sahm Rule calculations
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Union
import warnings

import config

class DataTransformer:
    """
    Handles all data transformations for macro indicators.
    
    This class provides methods to transform raw FRED series data into
    the derived indicators used for signal generation.
    """
    
    def __init__(self):
        """Initialize the data transformer."""
        pass
    
    def calculate_yield_curve_spread(self, df: pd.DataFrame) -> pd.Series:
        """
        Calculate yield curve spread (10Y - 2Y Treasury yields).
        
        Args:
            df: DataFrame with 'DGS10' and 'DGS2' columns
            
        Returns:
            pandas Series with yield curve spread
        """
        if df.empty or 'DGS10' not in df.columns or 'DGS2' not in df.columns:
            warnings.warn("Missing required columns for yield curve spread calculation")
            return pd.Series(dtype=float)
        
        # Calculate spread: 10Y - 2Y
        spread = df['DGS10'] - df['DGS2']
        
        # Convert to percentage points
        spread = spread / 100
        
        return spread
    
    def calculate_credit_spread(self, df: pd.DataFrame) -> pd.Series:
        """
        Calculate corporate bond credit spread (BAA - AAA).
        
        Args:
            df: DataFrame with 'BAA' and 'AAA' columns
            
        Returns:
            pandas Series with credit spread in percentage points
        """
        if df.empty or 'BAA' not in df.columns or 'AAA' not in df.columns:
            warnings.warn("Missing required columns for credit spread calculation")
            return pd.Series(dtype=float)
        
        # Calculate spread: BAA - AAA
        spread = df['BAA'] - df['AAA']
        
        # Convert to percentage points
        spread = spread / 100
        
        return spread
    
    def calculate_yoy_change(self, series: pd.Series, periods: int = 12) -> pd.Series:
        """
        Calculate year-over-year percentage change.
        
        Args:
            series: pandas Series with numeric values
            periods: Number of periods for YoY calculation (default 12 for monthly data)
            
        Returns:
            pandas Series with YoY percentage change
        """
        if series.empty or len(series) < periods:
            warnings.warn(f"Insufficient data for YoY calculation: need {periods} periods, got {len(series)}")
            return pd.Series(dtype=float)
        
        # Calculate YoY change: (current / value_12_months_ago) - 1
        yoy_change = series.pct_change(periods=periods)
        
        # Convert to percentage
        yoy_change = yoy_change * 100
        
        return yoy_change
    
    def calculate_sahm_rule(self, df: pd.DataFrame) -> pd.Series:
        """
        Calculate Sahm Rule: 3-month average - 12-month low ≥ 0.5 percentage points.
        
        Args:
            df: DataFrame with 'UNRATE' column
            
        Returns:
            pandas Series with Sahm Rule values
        """
        if df.empty or 'UNRATE' not in df.columns:
            warnings.warn("Missing UNRATE column for Sahm Rule calculation")
            return pd.Series(dtype=float)
        
        unemployment = df['UNRATE']
        
        if len(unemployment) < 12:
            warnings.warn("Insufficient unemployment data for Sahm Rule calculation")
            return pd.Series(dtype=float)
        
        # Calculate 3-month moving average
        ma_3m = unemployment.rolling(window=3).mean()
        
        # Calculate 12-month rolling minimum
        min_12m = unemployment.rolling(window=12).min()
        
        # Calculate Sahm Rule: 3-mo avg - 12-mo low
        sahm_rule = ma_3m - min_12m
        
        return sahm_rule
    
    def calculate_jobless_claims_trend(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate jobless claims trend indicators.
        
        Args:
            df: DataFrame with 'ICSA' column (weekly data)
            
        Returns:
            DataFrame with 13-week and 52-week moving averages
        """
        if df.empty or 'ICSA' not in df.columns:
            warnings.warn("Missing ICSA column for jobless claims trend calculation")
            return pd.DataFrame()
        
        claims = df['ICSA']
        
        if len(claims) < 52:
            warnings.warn("Insufficient jobless claims data for trend calculation")
            return pd.DataFrame()
        
        result_df = df.copy()
        
        # Calculate 13-week moving average
        result_df['ma_13w'] = claims.rolling(window=13).mean()
        
        # Calculate 52-week moving average
        result_df['ma_52w'] = claims.rolling(window=52).mean()
        
        # Calculate trend indicator: 13-wk MA - 52-wk MA
        result_df['trend_indicator'] = result_df['ma_13w'] - result_df['ma_52w']
        
        return result_df
    
    def calculate_industrial_production_yoy(self, df: pd.DataFrame) -> pd.Series:
        """
        Calculate Industrial Production year-over-year change.
        
        Args:
            df: DataFrame with 'INDPRO' column
            
        Returns:
            pandas Series with YoY percentage change
        """
        if df.empty or 'INDPRO' not in df.columns:
            warnings.warn("Missing INDPRO column for industrial production YoY calculation")
            return pd.Series(dtype=float)
        
        production = df['INDPRO']
        return self.calculate_yoy_change(production)
    
    def calculate_leading_index_yoy(self, df: pd.DataFrame) -> pd.Series:
        """
        Calculate Leading Economic Index year-over-year change.
        
        Args:
            df: DataFrame with 'USSLIND' column
            
        Returns:
            pandas Series with YoY percentage change
        """
        if df.empty or 'USSLIND' not in df.columns:
            warnings.warn("Missing USSLIND column for leading index YoY calculation")
            return pd.Series(dtype=float)
        
        lei = df['USSLIND']
        return self.calculate_yoy_change(lei)
    
    def transform_indicator_data(self, indicator_name: str, df: pd.DataFrame) -> pd.DataFrame:
        """
        Transform raw data for a specific indicator.
        
        Args:
            indicator_name: Name of the indicator from config.FRED_SERIES
            df: Raw DataFrame with the indicator's series data
            
        Returns:
            DataFrame with transformed indicators ready for signal generation
        """
        if indicator_name not in config.FRED_SERIES:
            raise ValueError(f"Unknown indicator: {indicator_name}")
        
        if df.empty:
            return df
        
        indicator_config = config.FRED_SERIES[indicator_name]
        series_ids = indicator_config['series_ids']
        
        result_df = df.copy()
        
        if indicator_name == 'yield_curve':
            if 'DGS10' in df.columns and 'DGS2' in df.columns:
                result_df['yield_spread'] = self.calculate_yield_curve_spread(df)
                
        elif indicator_name == 'sahm_rule':
            if 'UNRATE' in df.columns:
                result_df['sahm_rule'] = self.calculate_sahm_rule(df)
                
        elif indicator_name == 'jobless_claims':
            if 'ICSA' in df.columns:
                result_df = self.calculate_jobless_claims_trend(df)
                
        elif indicator_name == 'industrial_production':
            if 'INDPRO' in df.columns:
                result_df['indpro_yoy'] = self.calculate_industrial_production_yoy(df)
                
        elif indicator_name == 'credit_spread':
            if 'BAA' in df.columns and 'AAA' in df.columns:
                result_df['credit_spread'] = self.calculate_credit_spread(df)
                
        elif indicator_name == 'leading_index':
            if 'USSLIND' in df.columns:
                result_df['lei_yoy'] = self.calculate_leading_index_yoy(df)
        
        return result_df
    
    def transform_all_indicators(self, indicator_data: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
        """
        Transform data for all indicators.
        
        Args:
            indicator_data: Dictionary mapping indicator names to raw DataFrames
            
        Returns:
            Dictionary mapping indicator names to transformed DataFrames
        """
        transformed_data = {}
        
        for indicator_name, df in indicator_data.items():
            try:
                transformed_df = self.transform_indicator_data(indicator_name, df)
                transformed_data[indicator_name] = transformed_df
            except Exception as e:
                warnings.warn(f"Error transforming {indicator_name}: {str(e)}")
                transformed_data[indicator_name] = df
        
        return transformed_data
    
    def align_frequencies(self, data_dict: Dict[str, pd.DataFrame]) -> pd.DataFrame:
        """
        Align all transformed indicators to a common monthly frequency.
        
        Args:
            data_dict: Dictionary mapping indicator names to transformed DataFrames
            
        Returns:
            DataFrame with all indicators aligned to monthly frequency
        """
        if not data_dict:
            return pd.DataFrame()
        
        # Find the common date range
        all_dates = set()
        for df in data_dict.values():
            if not df.empty:
                all_dates.update(df.index)
        
        if not all_dates:
            return pd.DataFrame()
        
        # Create a common date index
        common_dates = sorted(all_dates)
        common_index = pd.DatetimeIndex(common_dates)
        
        # Align all data to common index
        aligned_data = {}
        for indicator_name, df in data_dict.items():
            if not df.empty:
                # Reindex to common dates and forward fill
                aligned_df = df.reindex(common_index).fillna(method='ffill')
                aligned_data[indicator_name] = aligned_df
        
        # Combine all indicators
        if not aligned_data:
            return pd.DataFrame()
        
        # Create a comprehensive DataFrame
        combined_df = pd.DataFrame(index=common_index)
        
        for indicator_name, df in aligned_data.items():
            # Add transformed columns with indicator prefix
            for col in df.columns:
                if col not in ['DGS10', 'DGS2', 'UNRATE', 'ICSA', 'INDPRO', 'BAA', 'AAA', 'USSLIND']:
                    combined_df[f"{indicator_name}_{col}"] = df[col]
        
        return combined_df 