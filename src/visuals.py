"""
Visualization Module for Macro Dashboard MVP.

This module provides functions to create charts for each macro indicator,
including recession shading from NBER data and signal visualization.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Optional, Tuple, Union
import warnings
import os

import config

class MacroVisualizer:
    """
    Creates visualizations for macro indicators with recession shading.
    
    This class provides methods to plot each indicator with:
    - Historical data and threshold lines
    - Recession shading from NBER data
    - Signal flags and regime changes
    - Professional styling and formatting
    """
    
    def __init__(self, output_dir: str = None):
        """
        Initialize the visualizer.
        
        Args:
            output_dir: Directory to save chart files (if None, uses V1/out/charts)
        """
        if output_dir is None:
            # Use out/charts by default
            base_dir = os.path.dirname(os.path.abspath(__file__))
            self.output_dir = os.path.join(base_dir, '..', 'out', 'charts')
        else:
            self.output_dir = output_dir
            
        self._setup_plotting_style()
        
        # Create output directory if it doesn't exist
        os.makedirs(self.output_dir, exist_ok=True)
    
    def _setup_plotting_style(self):
        """Set up matplotlib and seaborn plotting styles."""
        # Set style
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")
        
        # Set figure size and DPI
        plt.rcParams['figure.figsize'] = (12, 8)
        plt.rcParams['figure.dpi'] = 100
        
        # Set font sizes
        plt.rcParams['font.size'] = 10
        plt.rcParams['axes.titlesize'] = 14
        plt.rcParams['axes.labelsize'] = 12
        plt.rcParams['xtick.labelsize'] = 10
        plt.rcParams['ytick.labelsize'] = 10
        plt.rcParams['legend.fontsize'] = 10
    
    def plot_yield_curve(self, df: pd.DataFrame, recession_data: pd.Series = None,
                         save_plot: bool = True) -> plt.Figure:
        """
        Plot yield curve spread with recession shading.
        
        Args:
            df: DataFrame with yield curve data
            recession_data: Series with recession periods (1 = recession, 0 = expansion)
            save_plot: Whether to save the plot to file
            
        Returns:
            matplotlib Figure object
        """
        if df.empty or 'yield_curve_yield_spread' not in df.columns:
            warnings.warn("Missing yield curve data for plotting")
            return None
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Plot yield curve spread
        spread = df['yield_curve_yield_spread']
        ax.plot(spread.index, spread.values, linewidth=2, color='blue', label='Yield Curve Spread')
        
        # Add threshold line at 0%
        ax.axhline(y=0, color='red', linestyle='--', alpha=0.7, label='Threshold (0%)')
        
        # Add recession shading
        if recession_data is not None and not recession_data.empty:
            self._add_recession_shading(ax, recession_data)
        
        # Add signal markers
        if 'signal_yield_curve' in df.columns:
            signals = df['signal_yield_curve']
            signal_dates = signals[signals].index
            if len(signal_dates) > 0:
                ax.scatter(signal_dates, spread.loc[signal_dates], 
                          color='red', s=100, marker='^', label='Signal Triggered', zorder=5)
        
        # Customize plot
        ax.set_title('Yield Curve Spread (10Y - 2Y Treasury)', fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('Spread (Percentage Points)')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        # Rotate x-axis labels for better readability
        plt.setp(ax.get_xticklabels(), rotation=45)
        
        # Tight layout
        plt.tight_layout()
        
        # Save plot if requested
        if save_plot:
            filename = os.path.join(self.output_dir, 'yield_curve_spread.png')
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Yield curve plot saved to {filename}")
        
        return fig
    
    def plot_sahm_rule(self, df: pd.DataFrame, recession_data: pd.Series = None,
                       save_plot: bool = True) -> plt.Figure:
        """
        Plot Sahm Rule with recession shading.
        
        Args:
            df: DataFrame with Sahm Rule data
            recession_data: Series with recession periods
            save_plot: Whether to save the plot to file
            
        Returns:
            matplotlib Figure object
        """
        if df.empty or 'sahm_rule_sahm_rule' not in df.columns:
            warnings.warn("Missing Sahm Rule data for plotting")
            return None
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Plot Sahm Rule
        sahm_rule = df['sahm_rule_sahm_rule']
        ax.plot(sahm_rule.index, sahm_rule.values, linewidth=2, color='green', label='Sahm Rule')
        
        # Add threshold line at 0.5%
        ax.axhline(y=0.5, color='red', linestyle='--', alpha=0.7, label='Threshold (0.5 pp)')
        
        # Add recession shading
        if recession_data is not None and not recession_data.empty:
            self._add_recession_shading(ax, recession_data)
        
        # Add signal markers
        if 'signal_sahm_rule' in df.columns:
            signals = df['signal_sahm_rule']
            signal_dates = signals[signals].index
            if len(signal_dates) > 0:
                ax.scatter(signal_dates, sahm_rule.loc[signal_dates], 
                          color='red', s=100, marker='^', label='Signal Triggered', zorder=5)
        
        # Customize plot
        ax.set_title('Sahm Rule (3-mo avg - 12-mo low)', fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('Unemployment Rate Difference (pp)')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        plt.setp(ax.get_xticklabels(), rotation=45)
        plt.tight_layout()
        
        if save_plot:
            filename = os.path.join(self.output_dir, 'sahm_rule.png')
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Sahm Rule plot saved to {filename}")
        
        return fig
    
    def plot_jobless_claims(self, df: pd.DataFrame, recession_data: pd.Series = None,
                           save_plot: bool = True) -> plt.Figure:
        """
        Plot jobless claims trend with recession shading.
        
        Args:
            df: DataFrame with jobless claims data
            recession_data: Series with recession periods
            save_plot: Whether to save the plot to file
            
        Returns:
            matplotlib Figure object
        """
        if df.empty or 'jobless_claims_trend_indicator' not in df.columns:
            warnings.warn("Missing jobless claims data for plotting")
            return None
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Plot trend indicator
        trend = df['jobless_claims_trend_indicator']
        ax.plot(trend.index, trend.values, linewidth=2, color='orange', label='13-wk MA - 52-wk MA')
        
        # Add threshold line at 0
        ax.axhline(y=0, color='red', linestyle='--', alpha=0.7, label='Threshold (0)')
        
        # Add recession shading
        if recession_data is not None and not recession_data.empty:
            self._add_recession_shading(ax, recession_data)
        
        # Add signal markers
        if 'signal_jobless_claims' in df.columns:
            signals = df['signal_jobless_claims']
            signal_dates = signals[signals].index
            if len(signal_dates) > 0:
                ax.scatter(signal_dates, trend.loc[signal_dates], 
                          color='red', s=100, marker='^', label='Signal Triggered', zorder=5)
        
        # Customize plot
        ax.set_title('Jobless Claims Trend (13-wk MA vs 52-wk MA)', fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('Difference (Thousands)')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        plt.setp(ax.get_xticklabels(), rotation=45)
        plt.tight_layout()
        
        if save_plot:
            filename = os.path.join(self.output_dir, 'jobless_claims_trend.png')
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Jobless claims plot saved to {filename}")
        
        return fig
    
    def plot_industrial_production(self, df: pd.DataFrame, recession_data: pd.Series = None,
                                  save_plot: bool = True) -> plt.Figure:
        """
        Plot industrial production YoY change with recession shading.
        
        Args:
            df: DataFrame with industrial production data
            recession_data: Series with recession periods
            save_plot: Whether to save the plot to file
            
        Returns:
            matplotlib Figure object
        """
        if df.empty or 'industrial_production_indpro_yoy' not in df.columns:
            warnings.warn("Missing industrial production data for plotting")
            return None
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Plot YoY change
        yoy_change = df['industrial_production_indpro_yoy']
        ax.plot(yoy_change.index, yoy_change.values, linewidth=2, color='purple', label='Industrial Production YoY')
        
        # Add threshold line at 0%
        ax.axhline(y=0, color='red', linestyle='--', alpha=0.7, label='Threshold (0%)')
        
        # Add recession shading
        if recession_data is not None and not recession_data.empty:
            self._add_recession_shading(ax, recession_data)
        
        # Add signal markers
        if 'signal_industrial_production' in df.columns:
            signals = df['signal_industrial_production']
            signal_dates = signals[signals].index
            if len(signal_dates) > 0:
                ax.scatter(signal_dates, yoy_change.loc[signal_dates], 
                          color='red', s=100, marker='^', label='Signal Triggered', zorder=5)
        
        # Customize plot
        ax.set_title('Industrial Production Year-over-Year Change', fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('YoY Change (%)')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        plt.setp(ax.get_xticklabels(), rotation=45)
        plt.tight_layout()
        
        if save_plot:
            filename = os.path.join(self.output_dir, 'industrial_production_yoy.png')
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Industrial production plot saved to {filename}")
        
        return fig
    
    def plot_credit_spread(self, df: pd.DataFrame, recession_data: pd.Series = None,
                          save_plot: bool = True) -> plt.Figure:
        """
        Plot credit spread with recession shading.
        
        Args:
            df: DataFrame with credit spread data
            recession_data: Series with recession periods
            save_plot: Whether to save the plot to file
            
        Returns:
            matplotlib Figure object
        """
        if df.empty or 'credit_spread_credit_spread' not in df.columns:
            warnings.warn("Missing credit spread data for plotting")
            return None
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Plot credit spread
        spread = df['credit_spread_credit_spread']
        ax.plot(spread.index, spread.values, linewidth=2, color='brown', label='Credit Spread (BAA - AAA)')
        
        # Add threshold line at 2.0%
        ax.axhline(y=2.0, color='red', linestyle='--', alpha=0.7, label='Threshold (2.0 pp)')
        
        # Add recession shading
        if recession_data is not None and not recession_data.empty:
            self._add_recession_shading(ax, recession_data)
        
        # Add signal markers
        if 'signal_credit_spread' in df.columns:
            signals = df['signal_credit_spread']
            signal_dates = signals[signals].index
            if len(signal_dates) > 0:
                ax.scatter(signal_dates, spread.loc[signal_dates], 
                          color='red', s=100, marker='^', label='Signal Triggered', zorder=5)
        
        # Customize plot
        ax.set_title('Corporate Bond Credit Spread (BAA - AAA)', fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('Spread (Percentage Points)')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        plt.setp(ax.get_xticklabels(), rotation=45)
        plt.tight_layout()
        
        if save_plot:
            filename = os.path.join(self.output_dir, 'credit_spread.png')
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Credit spread plot saved to {filename}")
        
        return fig
    
    def plot_leading_index(self, df: pd.DataFrame, recession_data: pd.Series = None,
                          save_plot: bool = True) -> plt.Figure:
        """
        Plot Leading Economic Index YoY change with recession shading.
        
        Args:
            df: DataFrame with leading index data
            recession_data: Series with recession periods
            save_plot: Whether to save the plot to file
            
        Returns:
            matplotlib Figure object
        """
        if df.empty or 'leading_index_lei_yoy' not in df.columns:
            warnings.warn("Missing leading index data for plotting")
            return None
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Plot YoY change
        yoy_change = df['leading_index_lei_yoy']
        ax.plot(yoy_change.index, yoy_change.values, linewidth=2, color='teal', label='Leading Economic Index YoY')
        
        # Add threshold line at -3%
        ax.axhline(y=-3.0, color='red', linestyle='--', alpha=0.7, label='Threshold (-3%)')
        
        # Add recession shading
        if recession_data is not None and not recession_data.empty:
            self._add_recession_shading(ax, recession_data)
        
        # Add signal markers
        if 'signal_leading_index' in df.columns:
            signals = df['signal_leading_index']
            signal_dates = signals[signals].index
            if len(signal_dates) > 0:
                ax.scatter(signal_dates, yoy_change.loc[signal_dates], 
                          color='red', s=100, marker='^', label='Signal Triggered', zorder=5)
        
        # Customize plot
        ax.set_title('Leading Economic Index Year-over-Year Change', fontweight='bold')
        ax.set_xlabel('Date')
        ax.set_ylabel('YoY Change (%)')
        ax.grid(True, alpha=0.3)
        ax.legend()
        
        plt.setp(ax.get_xticklabels(), rotation=45)
        plt.tight_layout()
        
        if save_plot:
            filename = os.path.join(self.output_dir, 'leading_economic_index.png')
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Leading index plot saved to {filename}")
        
        return fig
    
    def plot_regime_timeline(self, df: pd.DataFrame, recession_data: pd.Series = None,
                           save_plot: bool = True) -> plt.Figure:
        """
        Plot regime timeline with total score and recession shading.
        
        Args:
            df: DataFrame with regime and score data
            recession_data: Series with recession periods
            save_plot: Whether to save the plot to file
            
        Returns:
            matplotlib Figure object
        """
        if df.empty or 'total_score' not in df.columns:
            warnings.warn("Missing regime data for plotting")
            return None
        
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
        
        # Plot total score
        total_score = df['total_score']
        ax1.plot(total_score.index, total_score.values, linewidth=2, color='darkblue', label='Total Risk Score')
        
        # Add regime threshold lines
        neutral_min = config.REGIME_THRESHOLDS['neutral_min']
        risk_off_min = config.REGIME_THRESHOLDS['risk_off_min']
        
        ax1.axhline(y=neutral_min, color='orange', linestyle='--', alpha=0.7, label=f'Neutral Threshold ({neutral_min})')
        ax1.axhline(y=risk_off_min, color='red', linestyle='--', alpha=0.7, label=f'Risk-Off Threshold ({risk_off_min})')
        
        # Add recession shading to score plot
        if recession_data is not None and not recession_data.empty:
            self._add_recession_shading(ax1, recession_data)
        
        ax1.set_title('Macro Risk Dashboard - Total Score', fontweight='bold')
        ax1.set_ylabel('Risk Score (0-6)')
        ax1.grid(True, alpha=0.3)
        ax1.legend()
        ax1.set_ylim(-0.5, 6.5)
        
        # Plot regime classification
        if 'regime' in df.columns:
            regime = df['regime']
            
            # Create regime bands
            regime_colors = {'Risk-On': 'green', 'Neutral': 'orange', 'Risk-Off': 'red'}
            
            for regime_name, color in regime_colors.items():
                regime_mask = regime == regime_name
                if regime_mask.any():
                    ax2.fill_between(regime.index, 0, 1, where=regime_mask, 
                                   color=color, alpha=0.3, label=regime_name)
            
            # Add recession shading to regime plot
            if recession_data is not None and not recession_data.empty:
                self._add_recession_shading(ax2, recession_data)
            
            ax2.set_title('Risk Regime Classification', fontweight='bold')
            ax2.set_ylabel('Regime')
            ax2.set_yticks([0.5])
            ax2.set_yticklabels(['Regime'])
            ax2.legend()
        
        # Customize x-axis
        ax2.set_xlabel('Date')
        plt.setp(ax2.get_xticklabels(), rotation=45)
        
        plt.tight_layout()
        
        if save_plot:
            filename = os.path.join(self.output_dir, 'regime_timeline.png')
            plt.savefig(filename, dpi=300, bbox_inches='tight')
            print(f"Regime timeline plot saved to {filename}")
        
        return fig
    
    def _add_recession_shading(self, ax: plt.Axes, recession_data: pd.Series):
        """
        Add recession shading to a plot.
        
        Args:
            ax: matplotlib Axes object
            recession_data: Series with recession periods (1 = recession, 0 = expansion)
        """
        if recession_data.empty:
            return
        
        # Find recession periods
        recession_periods = recession_data[recession_data == 1]
        
        if len(recession_periods) == 0:
            return
        
        # Add gray shading for recession periods
        for date in recession_periods.index:
            ax.axvspan(date, date + pd.DateOffset(months=1), 
                      alpha=0.2, color='gray', zorder=1)
    
    def create_all_plots(self, df: pd.DataFrame, recession_data: pd.Series = None,
                         save_plots: bool = True) -> Dict[str, plt.Figure]:
        """
        Create all indicator plots.
        
        Args:
            df: DataFrame with all indicator data and signals
            recession_data: Series with recession periods
            save_plots: Whether to save plots to files
            
        Returns:
            Dictionary mapping plot names to Figure objects
        """
        plots = {}
        
        try:
            plots['yield_curve'] = self.plot_yield_curve(df, recession_data, save_plots)
        except Exception as e:
            warnings.warn(f"Error creating yield curve plot: {str(e)}")
        
        try:
            plots['sahm_rule'] = self.plot_sahm_rule(df, recession_data, save_plots)
        except Exception as e:
            warnings.warn(f"Error creating Sahm Rule plot: {str(e)}")
        
        try:
            plots['jobless_claims'] = self.plot_jobless_claims(df, recession_data, save_plots)
        except Exception as e:
            warnings.warn(f"Error creating jobless claims plot: {str(e)}")
        
        try:
            plots['industrial_production'] = self.plot_industrial_production(df, recession_data, save_plots)
        except Exception as e:
            warnings.warn(f"Error creating industrial production plot: {str(e)}")
        
        try:
            plots['credit_spread'] = self.plot_credit_spread(df, recession_data, save_plots)
        except Exception as e:
            warnings.warn(f"Error creating credit spread plot: {str(e)}")
        
        try:
            plots['leading_index'] = self.plot_leading_index(df, recession_data, save_plots)
        except Exception as e:
            warnings.warn(f"Error creating leading index plot: {str(e)}")
        
        try:
            plots['regime_timeline'] = self.plot_regime_timeline(df, recession_data, save_plots)
        except Exception as e:
            warnings.warn(f"Error creating regime timeline plot: {str(e)}")
        
        return plots 