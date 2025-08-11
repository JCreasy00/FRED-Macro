"""
Stock Data Module for Macro Dashboard MVP.

This module provides functions to fetch stock/ETF data from Yahoo Finance.
It's designed as a modular expansion to overlay market context on macro signals.
"""

import pandas as pd
import yfinance as yf
from typing import List, Optional, Union
from datetime import datetime, timedelta
import warnings

class StockDataFetcher:
    """
    Handles stock/ETF data retrieval from Yahoo Finance.
    
    This class provides methods to fetch historical price data and
    calculate common technical indicators for market context.
    """
    
    def __init__(self):
        """Initialize the stock data fetcher."""
        pass
    
    def fetch_stock_data(self, symbol: str, start_date: str = None, 
                        end_date: str = None, period: str = "1y") -> pd.DataFrame:
        """
        Fetch historical stock/ETF data from Yahoo Finance.
        
        Args:
            symbol: Stock/ETF symbol (e.g., 'SPY', 'QQQ', '^VIX')
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            period: Time period if start/end not specified ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max')
            
        Returns:
            DataFrame with OHLCV data and datetime index
        """
        try:
            ticker = yf.Ticker(symbol)
            
            if start_date and end_date:
                df = ticker.history(start=start_date, end=end_date)
            else:
                df = ticker.history(period=period)
            
            if df.empty:
                warnings.warn(f"No data returned for symbol {symbol}")
                return pd.DataFrame()
            
            # Ensure datetime index
            if not isinstance(df.index, pd.DatetimeIndex):
                df.index = pd.to_datetime(df.index)
            
            return df
            
        except Exception as e:
            warnings.warn(f"Error fetching data for {symbol}: {str(e)}")
            return pd.DataFrame()
    
    def fetch_multiple_stocks(self, symbols: List[str], start_date: str = None, 
                             end_date: str = None, period: str = "1y") -> pd.DataFrame:
        """
        Fetch data for multiple stocks/ETFs.
        
        Args:
            symbols: List of stock/ETF symbols
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            period: Time period if start/end not specified
            
        Returns:
            DataFrame with OHLCV data for all symbols (multi-level columns)
        """
        all_data = {}
        
        for symbol in symbols:
            df = self.fetch_stock_data(symbol, start_date, end_date, period)
            if not df.empty:
                # Add symbol prefix to column names
                df.columns = [f"{symbol}_{col}" for col in df.columns]
                all_data[symbol] = df
        
        if not all_data:
            return pd.DataFrame()
        
        # Combine all data
        combined_df = pd.concat(all_data.values(), axis=1)
        
        # Forward fill missing values
        combined_df = combined_df.fillna(method='ffill')
        
        return combined_df
    
    def calculate_returns(self, df: pd.DataFrame, price_col: str = 'Close', 
                         periods: List[int] = [1, 5, 21, 63, 252]) -> pd.DataFrame:
        """
        Calculate returns over various periods.
        
        Args:
            df: DataFrame with price data
            price_col: Column name for price data
            periods: List of periods for return calculation (in trading days)
            
        Returns:
            DataFrame with return columns added
        """
        if df.empty or price_col not in df.columns:
            return df
        
        result_df = df.copy()
        
        for period in periods:
            if period <= len(df):
                result_df[f'return_{period}d'] = df[price_col].pct_change(period)
        
        return result_df
    
    def calculate_moving_averages(self, df: pd.DataFrame, price_col: str = 'Close',
                                periods: List[int] = [20, 50, 200]) -> pd.DataFrame:
        """
        Calculate moving averages over various periods.
        
        Args:
            df: DataFrame with price data
            price_col: Column name for price data
            periods: List of periods for moving average calculation (in trading days)
            
        Returns:
            DataFrame with moving average columns added
        """
        if df.empty or price_col not in df.columns:
            return df
        
        result_df = df.copy()
        
        for period in periods:
            if period <= len(df):
                result_df[f'ma_{period}d'] = df[price_col].rolling(window=period).mean()
        
        return result_df
    
    def calculate_volatility(self, df: pd.DataFrame, price_col: str = 'Close',
                           periods: List[int] = [21, 63]) -> pd.DataFrame:
        """
        Calculate rolling volatility over various periods.
        
        Args:
            df: DataFrame with price data
            price_col: Column name for price data
            periods: List of periods for volatility calculation (in trading days)
            
        Returns:
            DataFrame with volatility columns added
        """
        if df.empty or price_col not in df.columns:
            return df
        
        result_df = df.copy()
        
        for period in periods:
            if period <= len(df):
                # Calculate rolling standard deviation of returns
                returns = df[price_col].pct_change()
                result_df[f'volatility_{period}d'] = returns.rolling(window=period).std() * (252 ** 0.5)  # Annualized
        
        return result_df
    
    def get_market_context(self, symbols: List[str] = None, start_date: str = None,
                          end_date: str = None) -> pd.DataFrame:
        """
        Get comprehensive market context data.
        
        Args:
            symbols: List of market symbols (defaults to major indices)
            start_date: Start date in YYYY-MM-DD format
            end_date: End date in YYYY-MM-DD format
            
        Returns:
            DataFrame with market context indicators
        """
        if symbols is None:
            symbols = ['^GSPC', '^VIX', '^TNX', '^DXY']  # S&P 500, VIX, 10Y Treasury, Dollar Index
        
        # Fetch data
        df = self.fetch_multiple_stocks(symbols, start_date, end_date)
        
        if df.empty:
            return df
        
        # Calculate technical indicators for each symbol
        result_df = df.copy()
        
        for symbol in symbols:
            # Get columns for this symbol
            symbol_cols = [col for col in df.columns if col.startswith(symbol)]
            if not symbol_cols:
                continue
            
            # Find the Close price column
            close_col = f"{symbol}_Close"
            if close_col in df.columns:
                # Calculate returns
                result_df = self.calculate_returns(result_df, close_col)
                # Calculate moving averages
                result_df = self.calculate_moving_averages(result_df, close_col)
                # Calculate volatility
                result_df = self.calculate_volatility(result_df, close_col)
        
        return result_df
    
    def overlay_on_macro_signals(self, macro_df: pd.DataFrame, market_symbols: List[str] = None,
                                start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """
        Overlay market context data on macro signals DataFrame.
        
        Args:
            macro_df: DataFrame with macro signals (must have datetime index)
            market_symbols: List of market symbols to overlay
            start_date: Start date for market data
            end_date: End date for market data
            
        Returns:
            Combined DataFrame with macro signals and market context
        """
        if macro_df.empty:
            return macro_df
        
        # Get market context data
        market_df = self.get_market_context(market_symbols, start_date, end_date)
        
        if market_df.empty:
            return macro_df
        
        # Align indices and merge
        # Use outer join to preserve all dates
        combined_df = macro_df.join(market_df, how='outer')
        
        # Forward fill market data
        market_cols = [col for col in combined_df.columns if col not in macro_df.columns]
        if market_cols:
            combined_df[market_cols] = combined_df[market_cols].fillna(method='ffill')
        
        return combined_df 