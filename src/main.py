"""
Main Orchestration Script for FRED Macro Dashboard MVP.

This script orchestrates the entire macro dashboard workflow:
1. Fetch data from FRED API
2. Transform raw series into derived indicators
3. Generate signals and classify risk regimes
4. Create visualizations
5. Support testing modes (as-of snapshot and walk-forward backtest)

Usage:
    python main.py                    # Run current dashboard
    python main.py --asof YYYY-MM-DD # Run as-of snapshot
    python main.py --walkforward     # Run walk-forward backtest
"""

import argparse
import sys
import os
import warnings
from datetime import datetime, timedelta
import pandas as pd

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import FRED_API_KEY, FRED_SERIES, RECESSION_SERIES
from data_fred import FREDDataFetcher
from transforms import DataTransformer
from signals import SignalGenerator
from visuals import MacroVisualizer
from testing import MacroDashboardTester

def run_current_dashboard():
    """Run the current macro dashboard with latest available data."""
    print("="*60)
    print("FRED MACRO DASHBOARD MVP")
    print("="*60)
    print("Fetching current economic data...")
    
    try:
        # Initialize components
        fred_fetcher = FREDDataFetcher()
        transformer = DataTransformer()
        signal_generator = SignalGenerator()
        visualizer = MacroVisualizer()
        
        # Fetch data for all indicators
        print("\nFetching FRED data...")
        indicator_data = {}
        for indicator_name in FRED_SERIES.keys():
            try:
                df = fred_fetcher.fetch_indicator_data(indicator_name)
                indicator_data[indicator_name] = df
                print(f"  {indicator_name}: {len(df)} data points")
            except Exception as e:
                warnings.warn(f"Error fetching {indicator_name}: {str(e)}")
                indicator_data[indicator_name] = pd.DataFrame()
        
        # Fetch recession data
        print("Fetching recession data...")
        recession_data = fred_fetcher.fetch_recession_data()
        print(f"  Recession data: {len(recession_data)} data points")
        
        # Transform data
        print("\nTransforming indicator data...")
        transformed_data = transformer.transform_all_indicators(indicator_data)
        
        # Align frequencies
        aligned_data = transformer.align_frequencies(transformed_data)
        
        if aligned_data.empty:
            print("ERROR: No aligned data available. Check FRED API connection and data availability.")
            return
        
        print(f"Aligned data: {len(aligned_data)} monthly observations")
        
        # Generate signals
        print("\nGenerating signals...")
        signals_df = signal_generator.generate_all_signals(aligned_data)
        
        # Calculate total score
        signals_df['total_score'] = signal_generator.calculate_total_score(signals_df)
        
        # Classify regime
        signals_df['regime'] = signal_generator.classify_regime(signals_df)
        
        # Get latest signals
        latest_signals = signal_generator.get_latest_signals(signals_df)
        
        # Print current status
        print("\n" + "="*60)
        print("CURRENT MACRO DASHBOARD STATUS")
        print("="*60)
        print(f"Latest data: {aligned_data.index[-1].strftime('%Y-%m-%d')}")
        print()
        
        # Print indicator status
        print("INDICATOR STATUS:")
        print("-" * 40)
        
        for indicator_name, data in latest_signals.items():
            if indicator_name not in ['total_score', 'regime']:
                value = data.get('value', 'N/A')
                triggered = data.get('triggered', False)
                status = "TRIGGERED" if triggered else "Not Triggered"
                
                if indicator_name == 'yield_curve':
                    if isinstance(value, (int, float)) and not pd.isna(value):
                        print(f"Yield Curve Spread: {value:.2f}% ({status})")
                    else:
                        print(f"Yield Curve Spread: No data ({status})")
                elif indicator_name == 'sahm_rule':
                    print(f"Sahm Rule: {status}")
                elif indicator_name == 'jobless_claims':
                    print(f"Jobless Claims Trend: {status}")
                elif indicator_name == 'industrial_production':
                    if isinstance(value, (int, float)) and not pd.isna(value):
                        print(f"Industrial Production YoY: {value:.1f}% ({status})")
                    else:
                        print(f"Industrial Production YoY: No data ({status})")
                elif indicator_name == 'credit_spread':
                    if isinstance(value, (int, float)) and not pd.isna(value):
                        print(f"Credit Spread: {value:.1f} pp ({status})")
                    else:
                        print(f"Credit Spread: No data ({status})")
                elif indicator_name == 'leading_index':
                    if isinstance(value, (int, float)) and not pd.isna(value):
                        print(f"LEI YoY: {value:.1f}% ({status})")
                    else:
                        print(f"LEI YoY: No data ({status})")
        
        print("-" * 40)
        total_score = latest_signals.get('total_score', 0)
        regime = latest_signals.get('regime', 'Unknown')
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
        
        # Create visualizations
        print("\nCreating visualizations...")
        plots = visualizer.create_all_plots(signals_df, recession_data)
        print(f"Created {len(plots)} charts in out/charts/")
        
        # Save data
        print("\nSaving data...")
        # Create output directories (relative to root directory)
        base_dir = os.path.dirname(os.path.abspath(__file__))
        out_dir = os.path.join(base_dir, '..', 'out')
        charts_dir = os.path.join(out_dir, 'charts')
        data_dir = os.path.join(out_dir, 'data')
        
        os.makedirs(out_dir, exist_ok=True)
        os.makedirs(charts_dir, exist_ok=True)
        os.makedirs(data_dir, exist_ok=True)
        
        # Save signals data
        signals_df.to_csv(os.path.join(data_dir, 'current_signals.csv'))
        print("  Current signals saved to out/data/current_signals.csv")
        
        # Save recession data
        recession_data.to_csv(os.path.join(data_dir, 'recession_data.csv'))
        print("  Recession data saved to out/data/recession_data.csv")
        
        print("\nDashboard complete! Check out/ directory for results.")
        
    except Exception as e:
        print(f"ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

def run_as_of_snapshot(as_of: str, horizon_months: int = 9):
    """Run as-of snapshot simulation."""
    print(f"Running as-of snapshot for {as_of}...")
    
    try:
        tester = MacroDashboardTester()
        results = tester.run_as_of_snapshot(as_of, horizon_months)
        
        if results:
            print(f"\nAs-of snapshot completed successfully for {as_of}")
        else:
            print(f"\nAs-of snapshot failed for {as_of}")
            
    except Exception as e:
        print(f"ERROR in as-of snapshot: {str(e)}")
        import traceback
        traceback.print_exc()

def run_walkforward(start: str, end: str, horizon_months: int = 9):
    """Run walk-forward backtest."""
    print(f"Running walk-forward backtest from {start} to {end}...")
    
    try:
        tester = MacroDashboardTester()
        results_df = tester.run_walkforward(start, end, horizon_months)
        
        if not results_df.empty:
            # Calculate and print performance metrics
            metrics = tester.calculate_performance_metrics(results_df)
            tester.print_performance_summary(metrics)
            
            print(f"\nWalk-forward backtest completed successfully")
            print(f"Results saved to out/data/walkforward_results.csv")
        else:
            print(f"\nWalk-forward backtest failed")
            
    except Exception as e:
        print(f"ERROR in walk-forward backtest: {str(e)}")
        import traceback
        traceback.print_exc()

def main():
    """Main entry point with CLI argument parsing."""
    parser = argparse.ArgumentParser(
        description="FRED Macro Dashboard MVP - Economic Risk Monitoring System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py                           # Run current dashboard
  python main.py --asof 2007-06-30        # Run as-of snapshot for June 2007
  python main.py --asof 2007-06-30 --horizon 12  # 12-month horizon
  python main.py --walkforward             # Run walk-forward backtest
  python main.py --walkforward --start 1985-01-01 --end 2020-12-31
        """
    )
    
    # Add arguments
    parser.add_argument('--asof', type=str, metavar='YYYY-MM-DD',
                       help='Run as-of snapshot for specified date')
    parser.add_argument('--horizon', type=int, default=9, metavar='MONTHS',
                       help='Horizon for recession prediction (default: 9 months)')
    parser.add_argument('--walkforward', action='store_true',
                       help='Run walk-forward backtest')
    parser.add_argument('--start', type=str, metavar='YYYY-MM-DD',
                       help='Start date for walk-forward backtest')
    parser.add_argument('--end', type=str, metavar='YYYY-MM-DD',
                       help='End date for walk-forward backtest')
    
    args = parser.parse_args()
    
    # Check if FRED API key is available
    if not FRED_API_KEY:
        print("ERROR: FRED_API_KEY environment variable is required.")
        print("Please set it in your .env file or environment variables.")
        print("\nTo get a FRED API key:")
        print("1. Go to https://fred.stlouisfed.org/docs/api/api_key.html")
        print("2. Request a free API key")
        print("3. Add FRED_API_KEY=your_key_here to your .env file")
        return
    
    # Create output directories (relative to root directory)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.path.join(base_dir, '..', 'out')
    charts_dir = os.path.join(out_dir, 'charts')
    data_dir = os.path.join(out_dir, 'data')
    
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(charts_dir, exist_ok=True)
    os.makedirs(data_dir, exist_ok=True)
    
    # Run appropriate mode
    if args.asof:
        # As-of snapshot mode
        run_as_of_snapshot(args.asof, args.horizon)
        
    elif args.walkforward:
        # Walk-forward backtest mode
        start_date = args.start or '1985-01-01'
        end_date = args.end or datetime.now().strftime('%Y-%m-%d')
        run_walkforward(start_date, end_date, args.horizon)
        
    else:
        # Current dashboard mode (default)
        run_current_dashboard()

if __name__ == "__main__":
    main() 