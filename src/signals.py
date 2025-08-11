"""
Signal Generation Module for Macro Dashboard MVP.

This module contains functions to generate binary signals for each macro indicator
based on historical thresholds and persistence rules. It implements the signal logic
for all six core indicators and calculates the overall risk regime.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Union
import warnings

import config

class SignalGenerator:
    """
    Generates binary signals for macro indicators based on thresholds and persistence.
    
    This class implements the signal logic for all six core indicators:
    - Yield curve spread
    - Sahm Rule
    - Jobless claims trend
    - Industrial production YoY
    - Credit spread
    - Leading Economic Index YoY
    """
    
    def __init__(self):
        """Initialize the signal generator."""
        pass
    
    def check_yield_curve_signal(self, df: pd.DataFrame) -> pd.Series:
        """
        Check yield curve spread signal: spread ≤ 0% for ≥ 2 consecutive months.
        
        Args:
            df: DataFrame with 'yield_curve_yield_spread' column
            
        Returns:
            pandas Series with boolean signals (True = triggered)
        """
        if df.empty or 'yield_curve_yield_spread' not in df.columns:
            warnings.warn("Missing yield curve spread data for signal generation")
            return pd.Series(dtype=bool)
        
        spread = df['yield_curve_yield_spread']
        
        # Check if spread <= 0%
        below_threshold = spread <= 0
        
        # Apply persistence rule: must persist for 2 consecutive months
        signal = self._apply_persistence_rule(below_threshold, 2)
        
        return signal
    
    def check_sahm_rule_signal(self, df: pd.DataFrame) -> pd.Series:
        """
        Check Sahm Rule signal: 3-mo avg - 12-mo low ≥ 0.5 pp.
        
        Args:
            df: DataFrame with 'sahm_rule_sahm_rule' column
            
        Returns:
            pandas Series with boolean signals (True = triggered)
        """
        if df.empty or 'sahm_rule_sahm_rule' not in df.columns:
            warnings.warn("Missing Sahm Rule data for signal generation")
            return pd.Series(dtype=bool)
        
        sahm_rule = df['sahm_rule_sahm_rule']
        
        # Check if Sahm Rule >= 0.5 percentage points
        above_threshold = sahm_rule >= 0.5
        
        # Sahm Rule triggers immediately (no persistence requirement)
        return above_threshold
    
    def check_jobless_claims_signal(self, df: pd.DataFrame) -> pd.Series:
        """
        Check jobless claims trend signal: 13-wk MA ≥ 52-wk MA for ≥ 4 weeks.
        
        Args:
            df: DataFrame with 'jobless_claims_trend_indicator' column
            
        Returns:
            pandas Series with boolean signals (True = triggered)
        """
        if df.empty or 'jobless_claims_trend_indicator' not in df.columns:
            warnings.warn("Missing jobless claims trend data for signal generation")
            return pd.Series(dtype=bool)
        
        trend = df['jobless_claims_trend_indicator']
        
        # Check if 13-wk MA >= 52-wk MA (trend_indicator >= 0)
        above_threshold = trend >= 0
        
        # Apply persistence rule: must persist for 4 weeks (approximately 1 month)
        # Since we're working with monthly data, we'll use 1 month persistence
        signal = self._apply_persistence_rule(above_threshold, 1)
        
        return signal
    
    def check_industrial_production_signal(self, df: pd.DataFrame) -> pd.Series:
        """
        Check industrial production signal: YoY % change ≤ 0% for ≥ 2 consecutive months.
        
        Args:
            df: DataFrame with 'industrial_production_indpro_yoy' column
            
        Returns:
            pandas Series with boolean signals (True = triggered)
        """
        if df.empty or 'industrial_production_indpro_yoy' not in df.columns:
            warnings.warn("Missing industrial production YoY data for signal generation")
            return pd.Series(dtype=bool)
        
        yoy_change = df['industrial_production_indpro_yoy']
        
        # Check if YoY change <= 0%
        below_threshold = yoy_change <= 0
        
        # Apply persistence rule: must persist for 2 consecutive months
        signal = self._apply_persistence_rule(below_threshold, 2)
        
        return signal
    
    def check_credit_spread_signal(self, df: pd.DataFrame) -> pd.Series:
        """
        Check credit spread signal: spread ≥ 2.0 pp for ≥ 1 month.
        
        Args:
            df: DataFrame with 'credit_spread_credit_spread' column
            
        Returns:
            pandas Series with boolean signals (True = triggered)
        """
        if df.empty or 'credit_spread_credit_spread' not in df.columns:
            warnings.warn("Missing credit spread data for signal generation")
            return pd.Series(dtype=bool)
        
        spread = df['credit_spread_credit_spread']
        
        # Check if credit spread >= 2.0 percentage points
        above_threshold = spread >= 2.0
        
        # Apply persistence rule: must persist for 1 month
        signal = self._apply_persistence_rule(above_threshold, 1)
        
        return signal
    
    def check_leading_index_signal(self, df: pd.DataFrame) -> pd.Series:
        """
        Check Leading Economic Index signal: YoY % change ≤ -3%.
        
        Args:
            df: DataFrame with 'leading_index_lei_yoy' column
            
        Returns:
            pandas Series with boolean signals (True = triggered)
        """
        if df.empty or 'leading_index_lei_yoy' not in df.columns:
            warnings.warn("Missing Leading Economic Index YoY data for signal generation")
            return pd.Series(dtype=bool)
        
        yoy_change = df['leading_index_lei_yoy']
        
        # Check if YoY change <= -3%
        below_threshold = yoy_change <= -3.0
        
        # Leading Index triggers immediately (no persistence requirement)
        return below_threshold
    
    def _apply_persistence_rule(self, condition: pd.Series, persistence_months: int) -> pd.Series:
        """
        Apply persistence rule to a boolean condition.
        
        Args:
            condition: Boolean Series indicating when condition is met
            persistence_months: Number of consecutive months required
            
        Returns:
            Boolean Series with persistence rule applied
        """
        if persistence_months <= 1:
            return condition
        
        # Create a rolling sum of the condition
        # If sum >= persistence_months, the condition has persisted long enough
        rolling_sum = condition.rolling(window=persistence_months, min_periods=persistence_months).sum()
        
        # Signal is True when rolling sum equals persistence_months
        signal = rolling_sum == persistence_months
        
        return signal
    
    def generate_all_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate signals for all indicators.
        
        Args:
            df: DataFrame with transformed indicator data
            
        Returns:
            DataFrame with all signals added as boolean columns
        """
        if df.empty:
            return df
        
        result_df = df.copy()
        
        # Generate signals for each indicator
        try:
            result_df['signal_yield_curve'] = self.check_yield_curve_signal(df)
        except Exception as e:
            warnings.warn(f"Error generating yield curve signal: {str(e)}")
            result_df['signal_yield_curve'] = False
        
        try:
            result_df['signal_sahm_rule'] = self.check_sahm_rule_signal(df)
        except Exception as e:
            warnings.warn(f"Error generating Sahm Rule signal: {str(e)}")
            result_df['signal_sahm_rule'] = False
        
        try:
            result_df['signal_jobless_claims'] = self.check_jobless_claims_signal(df)
        except Exception as e:
            warnings.warn(f"Error generating jobless claims signal: {str(e)}")
            result_df['signal_jobless_claims'] = False
        
        try:
            result_df['signal_industrial_production'] = self.check_industrial_production_signal(df)
        except Exception as e:
            warnings.warn(f"Error generating industrial production signal: {str(e)}")
            result_df['signal_sahm_rule'] = False
        
        try:
            result_df['signal_credit_spread'] = self.check_credit_spread_signal(df)
        except Exception as e:
            warnings.warn(f"Error generating credit spread signal: {str(e)}")
            result_df['signal_credit_spread'] = False
        
        try:
            result_df['signal_leading_index'] = self.check_leading_index_signal(df)
        except Exception as e:
            warnings.warn(f"Error generating leading index signal: {str(e)}")
            result_df['signal_leading_index'] = False
        
        return result_df
    
    def calculate_total_score(self, df: pd.DataFrame) -> pd.Series:
        """
        Calculate total risk score based on all signals.
        
        Args:
            df: DataFrame with signal columns
            
        Returns:
            pandas Series with total risk score (0-6)
        """
        if df.empty:
            return pd.Series(dtype=int)
        
        # Get all signal columns
        signal_cols = [col for col in df.columns if col.startswith('signal_')]
        
        if not signal_cols:
            return pd.Series(dtype=int)
        
        # Sum all signals to get total score
        total_score = df[signal_cols].sum(axis=1)
        
        return total_score
    
    def classify_regime(self, df: pd.DataFrame) -> pd.Series:
        """
        Classify risk regime based on total score and persistence rules.
        
        Args:
            df: DataFrame with total_score column
            
        Returns:
            pandas Series with regime classification ('Risk-On', 'Neutral', 'Risk-Off')
        """
        if df.empty or 'total_score' not in df.columns:
            return pd.Series(dtype=str)
        
        total_score = df['total_score']
        
        # Initialize regime classification
        regime = pd.Series(index=total_score.index, dtype=str)
        
        # Apply regime thresholds
        neutral_min = config.REGIME_THRESHOLDS['neutral_min']
        risk_off_min = config.REGIME_THRESHOLDS['risk_off_min']
        
        # Classify based on score
        regime[total_score < neutral_min] = 'Risk-On'
        regime[(total_score >= neutral_min) & (total_score < risk_off_min)] = 'Neutral'
        regime[total_score >= risk_off_min] = 'Risk-Off'
        
        # Apply persistence rule for regime changes
        regime = self._apply_regime_persistence(regime, total_score)
        
        return regime
    
    def _apply_regime_persistence(self, regime: pd.Series, total_score: pd.Series) -> pd.Series:
        """
        Apply persistence rule to regime classification to avoid frequent changes.
        
        Args:
            regime: Series with regime classification
            total_score: Series with total risk score
            
        Returns:
            Series with persistence rule applied to regime
        """
        persistence_months = config.REGIME_THRESHOLDS['persistence_months']
        cooloff_months = config.REGIME_THRESHOLDS['cooloff_months']
        
        if persistence_months <= 1:
            return regime
        
        # Create a copy to modify
        stable_regime = regime.copy()
        
        # Apply persistence rule: regime must persist for specified months
        for i in range(len(regime)):
            if i < persistence_months - 1:
                continue
            
            # Check if regime has been consistent for persistence_months
            recent_regimes = regime.iloc[i-persistence_months+1:i+1]
            if len(recent_regimes) == persistence_months and len(set(recent_regimes)) == 1:
                # Regime has been consistent, keep it
                pass
            else:
                # Regime hasn't been consistent, revert to previous stable regime
                if i > 0:
                    stable_regime.iloc[i] = stable_regime.iloc[i-1]
        
        return stable_regime
    
    def get_latest_signals(self, df: pd.DataFrame) -> Dict[str, any]:
        """
        Get the latest signal values and status for all indicators.
        
        Args:
            df: DataFrame with signals and transformed data
            
        Returns:
            Dictionary with latest signal information
        """
        if df.empty:
            return {}
        
        latest_data = df.iloc[-1]
        
        signals = {
            'yield_curve': {
                'value': latest_data.get('yield_curve_yield_spread', np.nan),
                'triggered': latest_data.get('signal_yield_curve', False),
                'description': 'Yield curve spread ≤ 0% for ≥ 2 consecutive months'
            },
            'sahm_rule': {
                'value': latest_data.get('sahm_rule_sahm_rule', np.nan),
                'triggered': latest_data.get('signal_sahm_rule', False),
                'description': '3-mo avg – 12-mo low ≥ 0.5 pp'
            },
            'jobless_claims': {
                'value': latest_data.get('jobless_claims_trend_indicator', np.nan),
                'triggered': latest_data.get('signal_jobless_claims', False),
                'description': '13-wk MA ≥ 52-wk MA for ≥ 4 weeks'
            },
            'industrial_production': {
                'value': latest_data.get('industrial_production_indpro_yoy', np.nan),
                'triggered': latest_data.get('signal_industrial_production', False),
                'description': 'YoY % change ≤ 0% for ≥ 2 months'
            },
            'credit_spread': {
                'value': latest_data.get('credit_spread_credit_spread', np.nan),
                'triggered': latest_data.get('signal_credit_spread', False),
                'description': 'Credit spread ≥ 2.0 pp for ≥ 1 month'
            },
            'leading_index': {
                'value': latest_data.get('leading_index_lei_yoy', np.nan),
                'triggered': latest_data.get('signal_leading_index', False),
                'description': 'YoY % change ≤ –3%'
            }
        }
        
        # Add total score and regime
        signals['total_score'] = latest_data.get('total_score', 0)
        signals['regime'] = latest_data.get('regime', 'Unknown')
        
        return signals 