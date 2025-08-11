"""
Evaluation Module for Macro Dashboard MVP.

This module provides comprehensive evaluation capabilities including:
- Performance metrics calculation (precision, recall, false alert rate)
- Lead time analysis
- Regime stability metrics
- Evaluation visualizations
- CSV export of evaluation results
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Optional, Tuple, Union
import warnings
import os

import config

class DashboardEvaluator:
    """
    Comprehensive evaluation of macro dashboard performance.
    
    This class provides methods to calculate performance metrics,
    analyze historical performance, and create evaluation visualizations.
    """
    
    def __init__(self, output_dir: str = 'out'):
        """
        Initialize the evaluator.
        
        Args:
            output_dir: Directory to save evaluation outputs
        """
        self.output_dir = output_dir
        self._setup_plotting_style()
        
        # Create output directories
        os.makedirs(f'{output_dir}/eval', exist_ok=True)
        os.makedirs(f'{output_dir}/eval/charts', exist_ok=True)
        os.makedirs(f'{output_dir}/eval/data', exist_ok=True)
    
    def _setup_plotting_style(self):
        """Set up matplotlib and seaborn plotting styles."""
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")
        
        plt.rcParams['figure.figsize'] = (12, 8)
        plt.rcParams['figure.dpi'] = 100
        plt.rcParams['font.size'] = 10
        plt.rcParams['axes.titlesize'] = 14
        plt.rcParams['axes.labelsize'] = 12
    
    def calculate_comprehensive_metrics(self, results_df: pd.DataFrame) -> Dict:
        """
        Calculate comprehensive performance metrics from walk-forward results.
        
        Args:
            results_df: DataFrame with walk-forward results
            
        Returns:
            Dictionary with comprehensive performance metrics
        """
        if results_df.empty:
            return {}
        
        try:
            metrics = {}
            
            # Basic counts
            total_obs = len(results_df)
            metrics['total_observations'] = total_obs
            
            # Recession analysis
            recession_actual = results_df['recession_within_horizon'].sum()
            metrics['recessions_actual'] = recession_actual
            metrics['recession_frequency'] = recession_actual / total_obs if total_obs > 0 else 0
            
            # Signal analysis
            risk_off_signals = (results_df['total_score'] >= 3).sum()
            neutral_signals = ((results_df['total_score'] >= 2) & (results_df['total_score'] < 3)).sum()
            risk_on_signals = (results_df['total_score'] < 2).sum()
            
            metrics['risk_off_signals'] = risk_off_signals
            metrics['neutral_signals'] = neutral_signals
            metrics['risk_on_signals'] = risk_on_signals
            
            # Signal frequencies
            metrics['risk_off_frequency'] = risk_off_signals / total_obs if total_obs > 0 else 0
            metrics['neutral_frequency'] = neutral_signals / total_obs if total_obs > 0 else 0
            metrics['risk_on_frequency'] = risk_on_signals / total_obs if total_obs > 0 else 0
            
            # Confusion matrix
            true_positives = ((results_df['total_score'] >= 3) & 
                            results_df['recession_within_horizon']).sum()
            false_positives = ((results_df['total_score'] >= 3) & 
                             ~results_df['recession_within_horizon']).sum()
            false_negatives = ((results_df['total_score'] < 3) & 
                             results_df['recession_within_horizon']).sum()
            true_negatives = ((results_df['total_score'] < 3) & 
                            ~results_df['recession_within_horizon']).sum()
            
            metrics['true_positives'] = true_positives
            metrics['false_positives'] = false_positives
            metrics['false_negatives'] = false_negatives
            metrics['true_negatives'] = true_negatives
            
            # Derived metrics
            if risk_off_signals > 0:
                metrics['precision'] = true_positives / risk_off_signals
                metrics['false_alert_rate'] = false_positives / risk_off_signals
            else:
                metrics['precision'] = 0.0
                metrics['false_alert_rate'] = 0.0
            
            if recession_actual > 0:
                metrics['recall'] = true_positives / recession_actual
                metrics['miss_rate'] = false_negatives / recession_actual
            else:
                metrics['recall'] = 0.0
                metrics['miss_rate'] = 0.0
            
            # F1 Score
            if metrics['precision'] + metrics['recall'] > 0:
                metrics['f1_score'] = 2 * (metrics['precision'] * metrics['recall']) / (metrics['precision'] + metrics['recall'])
            else:
                metrics['f1_score'] = 0.0
            
            # Specificity
            if true_negatives + false_positives > 0:
                metrics['specificity'] = true_negatives / (true_negatives + false_positives)
            else:
                metrics['specificity'] = 0.0
            
            # Accuracy
            metrics['accuracy'] = (true_positives + true_negatives) / total_obs if total_obs > 0 else 0
            
            # Regime stability analysis
            if 'regime' in results_df.columns:
                regime_metrics = self._calculate_regime_metrics(results_df)
                metrics.update(regime_metrics)
            
            # Lead time analysis
            lead_time_metrics = self._calculate_lead_time_metrics(results_df)
            metrics.update(lead_time_metrics)
            
            # Score distribution analysis
            score_metrics = self._calculate_score_metrics(results_df)
            metrics.update(score_metrics)
            
            return metrics
            
        except Exception as e:
            warnings.warn(f"Error calculating comprehensive metrics: {str(e)}")
            return {}
    
    def _calculate_regime_metrics(self, results_df: pd.DataFrame) -> Dict:
        """Calculate regime-related metrics."""
        try:
            regime = results_df['regime']
            
            # Count regime changes
            regime_changes = (regime != regime.shift(1)).sum()
            
            # Calculate regime durations
            regime_durations = []
            current_regime = None
            current_duration = 0
            
            for r in regime:
                if r == current_regime:
                    current_duration += 1
                else:
                    if current_regime is not None:
                        regime_durations.append(current_duration)
                    current_regime = r
                    current_duration = 1
            
            # Add the last regime
            if current_regime is not None:
                regime_durations.append(current_duration)
            
            # Calculate statistics
            if regime_durations:
                avg_duration = np.mean(regime_durations)
                median_duration = np.median(regime_durations)
                min_duration = np.min(regime_durations)
                max_duration = np.max(regime_durations)
            else:
                avg_duration = median_duration = min_duration = max_duration = 0
            
            return {
                'regime_changes': regime_changes,
                'avg_regime_duration': avg_duration,
                'median_regime_duration': median_duration,
                'min_regime_duration': min_duration,
                'max_regime_duration': max_duration,
                'regime_stability_index': 1 / (1 + regime_changes) if regime_changes > 0 else 1.0
            }
            
        except Exception as e:
            warnings.warn(f"Error calculating regime metrics: {str(e)}")
            return {}
    
    def _calculate_lead_time_metrics(self, results_df: pd.DataFrame) -> Dict:
        """Calculate lead time metrics for recession predictions."""
        try:
            # Find months where Risk-Off signal was given
            risk_off_months = results_df[results_df['total_score'] >= 3].index
            
            if len(risk_off_months) == 0:
                return {'avg_lead_time': 0, 'median_lead_time': 0, 'min_lead_time': 0, 'max_lead_time': 0}
            
            lead_times = []
            
            for risk_off_date in risk_off_months:
                # Look ahead to find next recession
                future_data = results_df.loc[risk_off_date:]
                recession_months = future_data[future_data['recession_within_horizon']].index
                
                if len(recession_months) > 0:
                    # Calculate months between Risk-Off signal and recession
                    next_recession = recession_months[0]
                    lead_time = (next_recession - risk_off_date).days / 30.44  # Approximate months
                    lead_times.append(lead_time)
            
            if lead_times:
                return {
                    'avg_lead_time': np.mean(lead_times),
                    'median_lead_time': np.median(lead_times),
                    'min_lead_time': np.min(lead_times),
                    'max_lead_time': np.max(lead_times),
                    'lead_time_std': np.std(lead_times)
                }
            else:
                return {'avg_lead_time': 0, 'median_lead_time': 0, 'min_lead_time': 0, 'max_lead_time': 0}
                
        except Exception as e:
            warnings.warn(f"Error calculating lead time metrics: {str(e)}")
            return {}
    
    def _calculate_score_metrics(self, results_df: pd.DataFrame) -> Dict:
        """Calculate score distribution metrics."""
        try:
            total_score = results_df['total_score']
            
            return {
                'avg_score': total_score.mean(),
                'median_score': total_score.median(),
                'min_score': total_score.min(),
                'max_score': total_score.max(),
                'score_std': total_score.std(),
                'score_skewness': total_score.skew(),
                'score_kurtosis': total_score.kurtosis()
            }
            
        except Exception as e:
            warnings.warn(f"Error calculating score metrics: {str(e)}")
            return {}
    
    def create_evaluation_plots(self, results_df: pd.DataFrame, metrics: Dict) -> Dict[str, plt.Figure]:
        """
        Create comprehensive evaluation visualizations.
        
        Args:
            results_df: DataFrame with walk-forward results
            metrics: Dictionary with performance metrics
            
        Returns:
            Dictionary mapping plot names to Figure objects
        """
        plots = {}
        
        try:
            # Confusion matrix heatmap
            plots['confusion_matrix'] = self._plot_confusion_matrix(metrics)
            
            # Score distribution
            plots['score_distribution'] = self._plot_score_distribution(results_df)
            
            # Regime timeline
            plots['regime_timeline'] = self._plot_regime_timeline(results_df)
            
            # Performance over time
            plots['performance_timeline'] = self._plot_performance_timeline(results_df)
            
            # ROC curve (if applicable)
            plots['roc_curve'] = self._plot_roc_curve(results_df)
            
            # Save all plots
            for name, fig in plots.items():
                if fig is not None:
                    filename = f'{self.output_dir}/eval/charts/{name}.png'
                    fig.savefig(filename, dpi=300, bbox_inches='tight')
                    print(f"Evaluation plot saved: {filename}")
            
        except Exception as e:
            warnings.warn(f"Error creating evaluation plots: {str(e)}")
        
        return plots
    
    def _plot_confusion_matrix(self, metrics: Dict) -> plt.Figure:
        """Create confusion matrix heatmap."""
        try:
            fig, ax = plt.subplots(figsize=(8, 6))
            
            # Create confusion matrix
            cm = np.array([
                [metrics.get('true_positives', 0), metrics.get('false_positives', 0)],
                [metrics.get('false_negatives', 0), metrics.get('true_negatives', 0)]
            ])
            
            # Create heatmap
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                       xticklabels=['Predicted Recession', 'Predicted No Recession'],
                       yticklabels=['Actual Recession', 'Actual No Recession'])
            
            ax.set_title('Confusion Matrix', fontweight='bold')
            ax.set_xlabel('Predicted')
            ax.set_ylabel('Actual')
            
            plt.tight_layout()
            return fig
            
        except Exception as e:
            warnings.warn(f"Error creating confusion matrix plot: {str(e)}")
            return None
    
    def _plot_score_distribution(self, results_df: pd.DataFrame) -> plt.Figure:
        """Create score distribution histogram."""
        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            
            # Create histogram
            ax.hist(results_df['total_score'], bins=range(8), alpha=0.7, edgecolor='black')
            
            # Add vertical lines for thresholds
            ax.axvline(x=2, color='orange', linestyle='--', alpha=0.7, label='Neutral Threshold')
            ax.axvline(x=3, color='red', linestyle='--', alpha=0.7, label='Risk-Off Threshold')
            
            ax.set_title('Distribution of Total Risk Scores', fontweight='bold')
            ax.set_xlabel('Total Risk Score')
            ax.set_ylabel('Frequency')
            ax.legend()
            ax.grid(True, alpha=0.3)
            
            plt.tight_layout()
            return fig
            
        except Exception as e:
            warnings.warn(f"Error creating score distribution plot: {str(e)}")
            return None
    
    def _plot_regime_timeline(self, results_df: pd.DataFrame) -> plt.Figure:
        """Create regime timeline visualization."""
        try:
            if 'regime' not in results_df.columns:
                return None
            
            fig, ax = plt.subplots(figsize=(14, 6))
            
            # Create regime bands
            regime_colors = {'Risk-On': 'green', 'Neutral': 'orange', 'Risk-Off': 'red'}
            
            for regime_name, color in regime_colors.items():
                regime_mask = results_df['regime'] == regime_name
                if regime_mask.any():
                    ax.fill_between(results_df.index, 0, 1, where=regime_mask, 
                                   color=color, alpha=0.3, label=regime_name)
            
            # Add recession markers
            recession_months = results_df[results_df['recession_within_horizon']].index
            if len(recession_months) > 0:
                ax.scatter(recession_months, [0.5] * len(recession_months), 
                          color='black', marker='s', s=50, label='Recession', zorder=5)
            
            ax.set_title('Risk Regime Timeline with Recession Markers', fontweight='bold')
            ax.set_xlabel('Date')
            ax.set_ylabel('Regime')
            ax.set_yticks([0.5])
            ax.set_yticklabels(['Regime'])
            ax.legend()
            
            plt.setp(ax.get_xticklabels(), rotation=45)
            plt.tight_layout()
            
            return fig
            
        except Exception as e:
            warnings.warn(f"Error creating regime timeline plot: {str(e)}")
            return None
    
    def _plot_performance_timeline(self, results_df: pd.DataFrame) -> plt.Figure:
        """Create performance timeline visualization."""
        try:
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10), sharex=True)
            
            # Plot 1: Rolling precision and recall
            window = min(24, len(results_df) // 4)  # 24 months or 1/4 of data
            
            if window > 1:
                # Calculate rolling metrics
                rolling_precision = results_df['total_score'].rolling(window=window).apply(
                    lambda x: self._calculate_rolling_precision(x, results_df.loc[x.index, 'recession_within_horizon'])
                )
                rolling_recall = results_df['total_score'].rolling(window=window).apply(
                    lambda x: self._calculate_rolling_recall(x, results_df.loc[x.index, 'recession_within_horizon'])
                )
                
                ax1.plot(rolling_precision.index, rolling_precision.values, label='Rolling Precision', linewidth=2)
                ax1.plot(rolling_recall.index, rolling_recall.values, label='Rolling Recall', linewidth=2)
                ax1.set_title('Rolling Performance Metrics', fontweight='bold')
                ax1.set_ylabel('Metric Value')
                ax1.legend()
                ax1.grid(True, alpha=0.3)
                ax1.set_ylim(0, 1)
            
            # Plot 2: Signal frequency over time
            risk_off_freq = results_df['total_score'].rolling(window=12).apply(lambda x: (x >= 3).sum() / len(x))
            ax2.plot(risk_off_freq.index, risk_off_freq.values, label='Risk-Off Signal Frequency (12-mo)', linewidth=2)
            ax2.set_title('Risk-Off Signal Frequency Over Time', fontweight='bold')
            ax2.set_xlabel('Date')
            ax2.set_ylabel('Frequency')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
            ax2.set_ylim(0, 1)
            
            plt.setp(ax2.get_xticklabels(), rotation=45)
            plt.tight_layout()
            
            return fig
            
        except Exception as e:
            warnings.warn(f"Error creating performance timeline plot: {str(e)}")
            return None
    
    def _plot_roc_curve(self, results_df: pd.DataFrame) -> plt.Figure:
        """Create ROC curve for different score thresholds."""
        try:
            # Calculate ROC curve for different thresholds
            thresholds = range(1, 7)
            tpr_list = []  # True Positive Rate (Recall)
            fpr_list = []  # False Positive Rate
            
            for threshold in thresholds:
                predictions = results_df['total_score'] >= threshold
                actuals = results_df['recession_within_horizon']
                
                tp = (predictions & actuals).sum()
                fp = (predictions & ~actuals).sum()
                tn = (~predictions & ~actuals).sum()
                fn = (~predictions & actuals).sum()
                
                tpr = tp / (tp + fn) if (tp + fn) > 0 else 0
                fpr = fp / (fp + tn) if (fp + tn) > 0 else 0
                
                tpr_list.append(tpr)
                fpr_list.append(fpr)
            
            fig, ax = plt.subplots(figsize=(8, 8))
            
            # Plot ROC curve
            ax.plot(fpr_list, tpr_list, 'bo-', linewidth=2, markersize=8)
            
            # Add threshold labels
            for i, threshold in enumerate(thresholds):
                ax.annotate(f'≥{threshold}', (fpr_list[i], tpr_list[i]), 
                           xytext=(5, 5), textcoords='offset points')
            
            # Add diagonal line
            ax.plot([0, 1], [0, 1], 'k--', alpha=0.5)
            
            ax.set_title('ROC Curve for Different Score Thresholds', fontweight='bold')
            ax.set_xlabel('False Positive Rate')
            ax.set_ylabel('True Positive Rate')
            ax.grid(True, alpha=0.3)
            ax.set_xlim(0, 1)
            ax.set_ylim(0, 1)
            
            plt.tight_layout()
            return fig
            
        except Exception as e:
            warnings.warn(f"Error creating ROC curve plot: {str(e)}")
            return None
    
    def _calculate_rolling_precision(self, scores: pd.Series, actuals: pd.Series) -> float:
        """Calculate precision for a rolling window."""
        if len(scores) == 0:
            return 0.0
        
        predictions = scores >= 3
        tp = (predictions & actuals).sum()
        fp = (predictions & ~actuals).sum()
        
        return tp / (tp + fp) if (tp + fp) > 0 else 0.0
    
    def _calculate_rolling_recall(self, scores: pd.Series, actuals: pd.Series) -> float:
        """Calculate recall for a rolling window."""
        if len(scores) == 0:
            return 0.0
        
        predictions = scores >= 3
        tp = (predictions & actuals).sum()
        fn = (~predictions & actuals).sum()
        
        return tp / (tp + fn) if (tp + fn) > 0 else 0.0
    
    def export_evaluation_results(self, results_df: pd.DataFrame, metrics: Dict):
        """Export evaluation results to CSV files."""
        try:
            # Export metrics summary
            metrics_df = pd.DataFrame([metrics])
            metrics_filename = f'{self.output_dir}/eval/data/performance_metrics.csv'
            metrics_df.to_csv(metrics_filename, index=False)
            print(f"Performance metrics exported to {metrics_filename}")
            
            # Export detailed results
            results_filename = f'{self.output_dir}/eval/data/detailed_results.csv'
            results_df.to_csv(results_filename)
            print(f"Detailed results exported to {results_filename}")
            
            # Export confusion matrix
            cm_data = {
                'metric': ['True Positives', 'False Positives', 'False Negatives', 'True Negatives'],
                'value': [
                    metrics.get('true_positives', 0),
                    metrics.get('false_positives', 0),
                    metrics.get('false_negatives', 0),
                    metrics.get('true_negatives', 0)
                ]
            }
            cm_df = pd.DataFrame(cm_data)
            cm_filename = f'{self.output_dir}/eval/data/confusion_matrix.csv'
            cm_df.to_csv(cm_filename, index=False)
            print(f"Confusion matrix exported to {cm_filename}")
            
        except Exception as e:
            warnings.warn(f"Error exporting evaluation results: {str(e)}")
    
    def print_comprehensive_summary(self, metrics: Dict):
        """Print a comprehensive summary of all metrics."""
        if not metrics:
            print("No performance metrics available")
            return
        
        print("\n" + "="*80)
        print("COMPREHENSIVE PERFORMANCE EVALUATION SUMMARY")
        print("="*80)
        
        # Basic statistics
        print("BASIC STATISTICS:")
        print("-" * 40)
        print(f"Total Observations: {metrics.get('total_observations', 0):,}")
        print(f"Actual Recessions: {metrics.get('recessions_actual', 0)}")
        print(f"Recession Frequency: {metrics.get('recession_frequency', 0):.1%}")
        print()
        
        # Signal analysis
        print("SIGNAL ANALYSIS:")
        print("-" * 40)
        print(f"Risk-Off Signals: {metrics.get('risk_off_signals', 0)} ({metrics.get('risk_off_frequency', 0):.1%})")
        print(f"Neutral Signals: {metrics.get('neutral_signals', 0)} ({metrics.get('neutral_frequency', 0):.1%})")
        print(f"Risk-On Signals: {metrics.get('risk_on_signals', 0)} ({metrics.get('risk_on_frequency', 0):.1%})")
        print()
        
        # Performance metrics
        print("PERFORMANCE METRICS:")
        print("-" * 40)
        print(f"Precision: {metrics.get('precision', 0):.3f}")
        print(f"Recall: {metrics.get('recall', 0):.3f}")
        print(f"F1 Score: {metrics.get('f1_score', 0):.3f}")
        print(f"Specificity: {metrics.get('specificity', 0):.3f}")
        print(f"Accuracy: {metrics.get('accuracy', 0):.3f}")
        print(f"False Alert Rate: {metrics.get('false_alert_rate', 0):.3f}")
        print()
        
        # Lead time analysis
        print("LEAD TIME ANALYSIS:")
        print("-" * 40)
        print(f"Average Lead Time: {metrics.get('avg_lead_time', 0):.1f} months")
        print(f"Median Lead Time: {metrics.get('median_lead_time', 0):.1f} months")
        print(f"Lead Time Range: {metrics.get('min_lead_time', 0):.1f} - {metrics.get('max_lead_time', 0):.1f} months")
        print()
        
        # Regime stability
        if 'regime_changes' in metrics:
            print("REGIME STABILITY:")
            print("-" * 40)
            print(f"Regime Changes: {metrics.get('regime_changes', 0)}")
            print(f"Average Regime Duration: {metrics.get('avg_regime_duration', 0):.1f} months")
            print(f"Regime Stability Index: {metrics.get('regime_stability_index', 0):.3f}")
            print()
        
        # Score analysis
        print("SCORE ANALYSIS:")
        print("-" * 40)
        print(f"Average Score: {metrics.get('avg_score', 0):.2f}")
        print(f"Score Standard Deviation: {metrics.get('score_std', 0):.2f}")
        print(f"Score Range: {metrics.get('min_score', 0)} - {metrics.get('max_score', 0)}")
        print()
        
        print("="*80) 