"""
Testing Module for Macro Dashboard MVP.

This module provides historical evaluation capabilities including:
- As-of snapshot simulator for point-in-time analysis
- Walk-forward backtest for continuous historical evaluation
- Performance metrics calculation
- Historical data export
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Union
from datetime import datetime, timedelta
import warnings
import os
import argparse

import config
from data_fred import FREDDataFetcher
from transforms import DataTransformer
from signals import SignalGenerator

class MacroDashboardTester:
    """
    Historical testing and evaluation for the macro dashboard.
    
    This class provides methods to test the dashboard's historical performance
    using both as-of snapshots and walk-forward backtesting.
    """
    
    def __init__(self):
        """Initialize the tester."""
        self.fred_fetcher = FREDDataFetcher()
        self.transformer = DataTransformer()
        self.signal_generator = SignalGenerator()
        
        # Create output directories (relative to V1 directory)
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.out_dir = os.path.join(base_dir, '..', 'out')
        self.data_dir = os.path.join(self.out_dir, 'data')
        os.makedirs(self.data_dir, exist_ok=True)
    
    def run_as_of_snapshot(self, as_of: str, horizon_months: int = 9) -> Dict:
        """
        Run as-of snapshot simulation for a specific date.
        
        This simulates what the dashboard would have shown as of a past date,
        applying release lag rules and using only data available at that time.
        
        Args:
            as_of: Date string in YYYY-MM-DD format
            horizon_months: Window to check for recession start (default 9)
            
        Returns:
            Dictionary with snapshot results
        """
        print(f"Running as-of snapshot for {as_of} with {horizon_months}-month horizon...")
        
        # Parse date
        as_of_date = pd.to_datetime(as_of)
        
        # Determine data cutoff dates based on release lag rules
        if as_of_date.day >= 25:  # End of month
            data_cutoff = as_of_date.replace(day=1)
        else:
            data_cutoff = as_of_date.replace(day=1) - pd.DateOffset(months=1)
        
        print(f"Data cutoff date: {data_cutoff.strftime('%Y-%m-%d')}")
        
        # Fetch data for all indicators with release lag applied
        indicator_data = {}
        for indicator_name in config.FRED_SERIES.keys():
            try:
                # Fetch data up to the cutoff date
                df = self.fred_fetcher.fetch_indicator_data(
                    indicator_name, 
                    end_date=data_cutoff.strftime('%Y-%m-%d'),
                    as_of_date=as_of
                )
                indicator_data[indicator_name] = df
                print(f"  {indicator_name}: {len(df)} data points")
            except Exception as e:
                warnings.warn(f"Error fetching {indicator_name}: {str(e)}")
                indicator_data[indicator_name] = pd.DataFrame()
        
        # Transform data
        print("Transforming indicator data...")
        transformed_data = self.transformer.transform_all_indicators(indicator_data)
        
        # Align frequencies
        aligned_data = self.transformer.align_frequencies(transformed_data)
        
        if aligned_data.empty:
            warnings.warn("No aligned data available for snapshot")
            return {}
        
        # Generate signals
        print("Generating signals...")
        signals_df = self.signal_generator.generate_all_signals(aligned_data)
        
        # Calculate total score
        signals_df['total_score'] = self.signal_generator.calculate_total_score(signals_df)
        
        # Classify regime
        signals_df['regime'] = self.signal_generator.classify_regime(signals_df)
        
        # Get latest values
        latest_signals = self.signal_generator.get_latest_signals(signals_df)
        
        # Check if recession occurred within horizon
        recession_within_horizon = self._check_recession_within_horizon(
            as_of_date, horizon_months
        )
        
        # Prepare results
        snapshot_results = {
            'as_of': as_of,
            'horizon_months': horizon_months,
            'data_cutoff': data_cutoff.strftime('%Y-%m-%d'),
            'latest_date': aligned_data.index[-1].strftime('%Y-%m-%d'),
            'indicators': latest_signals,
            'recession_within_horizon': recession_within_horizon
        }
        
        # Save snapshot results
        self._save_snapshot_results(snapshot_results)
        
        # Print summary
        self._print_snapshot_summary(snapshot_results)
        
        return snapshot_results
    
    def run_walkforward(self, start: str, end: str, horizon_months: int = 9) -> pd.DataFrame:
        """
        Run walk-forward backtest from start to end date.
        
        This simulates the dashboard running month-by-month, using only
        data available at each point in time.
        
        Args:
            start: Start date in YYYY-MM-DD format
            end: End date in YYYY-MM-DD format
            horizon_months: Window to check for recession start (default 9)
            
        Returns:
            DataFrame with walk-forward results
        """
        print(f"Running walk-forward backtest from {start} to {end}...")
        
        start_date = pd.to_datetime(start)
        end_date = pd.to_datetime(end)
        
        # Generate monthly dates
        dates = pd.date_range(start=start_date, end=end_date, freq='M')
        
        results = []
        
        for i, current_date in enumerate(dates):
            if i % 12 == 0:  # Progress update every year
                print(f"  Processing {current_date.strftime('%Y-%m')}...")
            
            try:
                # Run snapshot for this date
                snapshot = self.run_as_of_snapshot(
                    current_date.strftime('%Y-%m-%d'), 
                    horizon_months
                )
                
                if snapshot:
                    # Extract results for this date
                    row = {
                        'date': current_date.strftime('%Y-%m-%d'),
                        'recession_within_horizon': snapshot['recession_within_horizon']
                    }
                    
                    # Add indicator values and signals
                    indicators = snapshot['indicators']
                    for indicator_name, data in indicators.items():
                        if indicator_name not in ['total_score', 'regime']:
                            row[f'{indicator_name}_value'] = data.get('value', np.nan)
                            row[f'{indicator_name}_triggered'] = data.get('triggered', False)
                        else:
                            row[indicator_name] = data
                    
                    results.append(row)
                    
            except Exception as e:
                warnings.warn(f"Error processing {current_date}: {str(e)}")
                continue
        
        # Create results DataFrame
        if results:
            results_df = pd.DataFrame(results)
            results_df['date'] = pd.to_datetime(results_df['date'])
            results_df = results_df.set_index('date').sort_index()
            
            # Save results
            self._save_walkforward_results(results_df)
            
            print(f"Walk-forward backtest completed. Results saved to out/data/walkforward_results.csv")
            
            return results_df
        else:
            warnings.warn("No results generated from walk-forward backtest")
            return pd.DataFrame()
    
    def _check_recession_within_horizon(self, as_of_date: pd.Timestamp, horizon_months: int) -> bool:
        """
        Check if a recession started within the specified horizon.
        
        Args:
            as_of_date: Date to check from
            horizon_date: Number of months to look ahead
            
        Returns:
            True if recession started within horizon, False otherwise
        """
        try:
            # Fetch recession data
            end_date = as_of_date + pd.DateOffset(months=horizon_months)
            recession_data = self.fred_fetcher.fetch_recession_data(
                start_date=as_of_date.strftime('%Y-%m-%d'),
                end_date=end_date.strftime('%Y-%m-%d')
            )
            
            if recession_data.empty:
                return False
            
            # Check if any recession periods occurred
            recession_periods = recession_data[recession_data == 1]
            
            return len(recession_periods) > 0
            
        except Exception as e:
            warnings.warn(f"Error checking recession within horizon: {str(e)}")
            return False
    
    def _save_snapshot_results(self, results: Dict):
        """Save snapshot results to CSV file."""
        try:
            # Prepare row for CSV
            row = {
                'as_of': results['as_of'],
                'horizon_months': results['horizon_months'],
                'data_cutoff': results['data_cutoff'],
                'latest_date': results['latest_date'],
                'recession_within_horizon': results['recession_within_horizon']
            }
            
            # Add indicator values and signals
            indicators = results['indicators']
            for indicator_name, data in indicators.items():
                if indicator_name not in ['total_score', 'regime']:
                    row[f'{indicator_name}_value'] = data.get('value', np.nan)
                    row[f'{indicator_name}_triggered'] = data.get('triggered', False)
                else:
                    row[indicator_name] = data
            
            # Create DataFrame and save
            df = pd.DataFrame([row])
            
            # Append to existing file or create new one
            filename = os.path.join(self.data_dir, 'as_of_snapshots.csv')
            if os.path.exists(filename):
                existing_df = pd.read_csv(filename)
                df = pd.concat([existing_df, df], ignore_index=True)
            
            df.to_csv(filename, index=False)
            print(f"Snapshot results saved to {filename}")
            
        except Exception as e:
            warnings.warn(f"Error saving snapshot results: {str(e)}")
    
    def _save_walkforward_results(self, results_df: pd.DataFrame):
        """Save walk-forward results to CSV file."""
        try:
            filename = os.path.join(self.data_dir, 'walkforward_results.csv')
            results_df.to_csv(filename)
            print(f"Walk-forward results saved to {filename}")
            
        except Exception as e:
            warnings.warn(f"Error saving walk-forward results: {str(e)}")
    
    def _print_snapshot_summary(self, results: Dict):
        """Print a summary of snapshot results."""
        print("\n" + "="*60)
        print("AS-OF SNAPSHOT SUMMARY")
        print("="*60)
        print(f"Date: {results['as_of']}")
        print(f"Data cutoff: {results['data_cutoff']}")
        print(f"Latest data: {results['latest_date']}")
        print(f"Horizon: {results['horizon_months']} months")
        print(f"Recession within horizon: {results['recession_within_horizon']}")
        print()
        
        indicators = results['indicators']
        print("INDICATOR STATUS:")
        print("-" * 40)
        
        for indicator_name, data in indicators.items():
            if indicator_name not in ['total_score', 'regime']:
                value = data.get('value', np.nan)
                triggered = data.get('triggered', False)
                status = "TRIGGERED" if triggered else "Not Triggered"
                
                if pd.notna(value):
                    if indicator_name == 'yield_curve':
                        print(f"Yield Curve Spread: {value:.2f}% ({status})")
                    elif indicator_name == 'sahm_rule':
                        print(f"Sahm Rule: {status}")
                    elif indicator_name == 'jobless_claims':
                        print(f"Jobless Claims Trend: {status}")
                    elif indicator_name == 'industrial_production':
                        print(f"Industrial Production YoY: {value:.1f}% ({status})")
                    elif indicator_name == 'credit_spread':
                        print(f"Credit Spread: {value:.1f} pp ({status})")
                    elif indicator_name == 'leading_index':
                        print(f"LEI YoY: {value:.1f}% ({status})")
                else:
                    print(f"{indicator_name.replace('_', ' ').title()}: No data")
        
        print("-" * 40)
        total_score = indicators.get('total_score', 0)
        regime = indicators.get('regime', 'Unknown')
        print(f"Total Score: {total_score} / 6")
        print(f"Regime: {regime}")
        
        if total_score >= 3:
            risk_level = "Elevated Risk"
        elif total_score >= 2:
            risk_level = "Moderate Risk"
        else:
            risk_level = "Low Risk"
        
        print(f"Risk Level: {risk_level}")
        print("="*60)
    
    def calculate_performance_metrics(self, results_df: pd.DataFrame) -> Dict:
        """
        Calculate performance metrics from walk-forward results.
        
        Args:
            results_df: DataFrame with walk-forward results
            
        Returns:
            Dictionary with performance metrics
        """
        if results_df.empty:
            return {}
        
        try:
            # Calculate metrics
            metrics = {}
            
            # Total observations
            total_obs = len(results_df)
            metrics['total_observations'] = total_obs
            
            # Recession predictions
            recession_actual = results_df['recession_within_horizon'].sum()
            metrics['recessions_actual'] = recession_actual
            
            # Risk-Off signals (score >= 3)
            risk_off_signals = (results_df['total_score'] >= 3).sum()
            metrics['risk_off_signals'] = risk_off_signals
            
            # True Positives: Risk-Off followed by recession
            true_positives = ((results_df['total_score'] >= 3) & 
                            results_df['recession_within_horizon']).sum()
            metrics['true_positives'] = true_positives
            
            # False Positives: Risk-Off not followed by recession
            false_positives = ((results_df['total_score'] >= 3) & 
                             ~results_df['recession_within_horizon']).sum()
            metrics['false_positives'] = false_positives
            
            # False Negatives: No Risk-Off but recession occurred
            false_negatives = ((results_df['total_score'] < 3) & 
                             results_df['recession_within_horizon']).sum()
            metrics['false_negatives'] = false_negatives
            
            # True Negatives: No Risk-Off and no recession
            true_negatives = ((results_df['total_score'] < 3) & 
                            ~results_df['recession_within_horizon']).sum()
            metrics['true_negatives'] = true_negatives
            
            # Calculate derived metrics
            if risk_off_signals > 0:
                precision = true_positives / risk_off_signals
                metrics['precision'] = precision
            else:
                metrics['precision'] = 0.0
            
            if recession_actual > 0:
                recall = true_positives / recession_actual
                metrics['recall'] = recall
            else:
                metrics['recall'] = 0.0
            
            if risk_off_signals > 0:
                false_alert_rate = false_positives / risk_off_signals
                metrics['false_alert_rate'] = false_alert_rate
            else:
                metrics['false_alert_rate'] = 0.0
            
            # Regime stability
            if 'regime' in results_df.columns:
                regime_changes = (results_df['regime'] != results_df['regime'].shift(1)).sum()
                metrics['regime_changes'] = regime_changes
                metrics['avg_regime_duration'] = total_obs / (regime_changes + 1) if regime_changes > 0 else total_obs
            
            return metrics
            
        except Exception as e:
            warnings.warn(f"Error calculating performance metrics: {str(e)}")
            return {}
    
    def print_performance_summary(self, metrics: Dict):
        """Print a summary of performance metrics."""
        if not metrics:
            print("No performance metrics available")
            return
        
        print("\n" + "="*60)
        print("PERFORMANCE METRICS SUMMARY")
        print("="*60)
        print(f"Total Observations: {metrics.get('total_observations', 0)}")
        print(f"Actual Recessions: {metrics.get('recessions_actual', 0)}")
        print(f"Risk-Off Signals: {metrics.get('risk_off_signals', 0)}")
        print()
        
        print("SIGNAL PERFORMANCE:")
        print("-" * 30)
        print(f"True Positives: {metrics.get('true_positives', 0)}")
        print(f"False Positives: {metrics.get('false_positives', 0)}")
        print(f"False Negatives: {metrics.get('false_negatives', 0)}")
        print(f"True Negatives: {metrics.get('true_negatives', 0)}")
        print()
        
        print("METRICS:")
        print("-" * 30)
        print(f"Precision: {metrics.get('precision', 0):.3f}")
        print(f"Recall: {metrics.get('recall', 0):.3f}")
        print(f"False Alert Rate: {metrics.get('false_alert_rate', 0):.3f}")
        print()
        
        if 'regime_changes' in metrics:
            print("REGIME STABILITY:")
            print("-" * 30)
            print(f"Regime Changes: {metrics.get('regime_changes', 0)}")
            print(f"Avg Regime Duration: {metrics.get('avg_regime_duration', 0):.1f} months")
        
        print("="*60) 