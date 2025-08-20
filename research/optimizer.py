import numpy as np
import logging
from research.backtester import Backtester

class StrategyOptimizer:
    def __init__(self, config):
        self.config = config
        self.logger = logging.getLogger('optimizer')
        self.backtester = Backtester(config)
        
    async def optimize_strategy(self, strategy_class, param_ranges, start_date, end_date):
        """Optimize strategy parameters using grid search"""
        self.logger.info(f"Optimizing strategy {strategy_class.__name__}")
        
        best_params = None
        best_performance = float('-inf')
        
        # Generate all parameter combinations
        param_combinations = self.generate_param_combinations(param_ranges)
        
        # Test each parameter combination
        for i, params in enumerate(param_combinations):
            self.logger.info(f"Testing combination {i+1}/{len(param_combinations)}: {params}")
            
            # Create strategy instance with these parameters
            strategy = strategy_class(self.config, **params)
            
            # Run backtest
            portfolio = await self.backtester.run_backtest(strategy, start_date, end_date)
            
            # Evaluate performance
            performance = self.evaluate_performance(portfolio)
            
            # Update best parameters if this combination is better
            if performance > best_performance:
                best_performance = performance
                best_params = params
                
        return best_params, best_performance
        
    def generate_param_combinations(self, param_ranges):
        """Generate all combinations of parameters"""
        from itertools import product
        
        # Convert param ranges to lists of values
        param_lists = {}
        for param, values in param_ranges.items():
            if isinstance(values, (list, tuple)):
                param_lists[param] = values
            elif isinstance(values, dict) and 'min' in values and 'max' in values and 'step' in values:
                param_lists[param] = np.arange(values['min'], values['max'] + values['step'], values['step'])
            else:
                param_lists[param] = [values]
                
        # Generate all combinations
        keys = list(param_lists.keys())
        values = list(param_lists.values())
        
        combinations = []
        for combination in product(*values):
            combinations.append(dict(zip(keys, combination)))
            
        return combinations
        
    def evaluate_performance(self, portfolio):
        """Evaluate portfolio performance"""
        report = self.backtester.generate_report(portfolio)
        
        # Use Sharpe ratio as primary performance metric
        # Could be customized to use other metrics
        return report['sharpe_ratio']