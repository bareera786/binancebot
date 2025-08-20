import asyncio
import logging
import numpy as np
from datetime import datetime, timedelta
from data.market_scanner import MarketScanner
from core.strategy_engine import StrategyEngine
from core.risk_engine import RiskEngine
from core.execution_engine import ExecutionEngine
from utils.performance import PortfolioPerformance
from ml.training_module import AutoTrainer

class PortfolioManager:
    def __init__(self):
        from config.config import Config
        self.config = Config()
        self.logger = logging.getLogger('portfolio')
        self.scanner = MarketScanner(self.config)
        self.strategy = StrategyEngine(self.config)
        self.risk = RiskEngine(self.config)
        self.execution = ExecutionEngine(self.config)
        self.performance = PortfolioPerformance()
        self.auto_trainer = AutoTrainer(self.config)
        self.active_positions = {}
        self.closed_positions = []
        self.running = False
        self.last_training_time = datetime.now()
        
    async def initialize(self):
        """Initialize all components"""
        await self.scanner.initialize()
        await self.execution.initialize()
        await self.auto_trainer.initialize()
        self.logger.info("Portfolio manager initialized")
        
    async def start(self):
        """Start portfolio management"""
        self.running = True
        self.logger.info("Starting portfolio management")
        
        while self.running:
            try:
                # Step 1: Market scanning and selection
                opportunities = await self.scanner.scan_market()
                
                # Step 2: Strategy evaluation
                signals = await self.strategy.evaluate_opportunities(opportunities)
                
                # Step 3: Risk assessment
                trades = self.risk.assess_trades(signals, self.active_positions)
                
                # Step 4: Execution
                await self.execute_trades(trades, opportunities)
                
                # Step 5: Monitor open positions
                await self.monitor_positions(opportunities)
                
                # Step 6: Portfolio rebalancing
                await self.rebalance_portfolio()
                
                # Step 7: Performance tracking - FIXED: Now passing a single argument
                self.performance.update({
                    'active': self.active_positions,
                    'closed': self.closed_positions
                })
                
                # Step 8: Auto-training
                await self.auto_train()
                
                # Step 9: Reporting
                await self.generate_reports()
                
                await asyncio.sleep(60)  # Run every minute
                
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.logger.error(f"Portfolio error: {e}", exc_info=True)
                await asyncio.sleep(30)
    
    async def execute_trades(self, trades, opportunities):
        """Execute trades and collect training data"""
        for trade in trades:
            try:
                # Get market data for training
                symbol = trade['symbol']
                market_data = opportunities.get(symbol, [{}])[0] if opportunities.get(symbol) else {}
                indicators = market_data.get('indicators', {}) if isinstance(market_data, dict) else {}
                
                # Execute trade
                position = await self.execution.execute_trade(trade)
                
                if position:
                    # Store position with market data for training
                    position['entry_data'] = {
                        'market_data': market_data,
                        'indicators': indicators,
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    self.active_positions[symbol] = position
                    self.logger.info(f"Opened position for {symbol}: {position}")
                    
            except Exception as e:
                self.logger.error(f"Trade execution failed: {e}")
    
    async def monitor_positions(self, opportunities):
        """Monitor open positions and close if conditions are met"""
        for symbol, position in list(self.active_positions.items()):
            try:
                # Get current market data
                current_data = opportunities.get(symbol, [{}])[0] if opportunities.get(symbol) else {}
                current_price = current_data.get('close', position['entry_price'])
                
                # Check stop loss and take profit
                should_close = self.check_exit_conditions(position, current_price)
                
                if should_close:
                    # Close position
                    closed_position = await self.execution.close_position(position)
                    
                    if closed_position:
                        # Calculate profit/loss
                        profit_pct = (current_price - position['entry_price']) / position['entry_price']
                        outcome = 1 if profit_pct > 0 else 0
                        
                        # Collect training data
                        if self.config.auto_training['enabled']:
                            await self.auto_trainer.collect_training_sample(
                                market_data=position['entry_data']['market_data'],
                                indicators=position['entry_data']['indicators'],
                                signal=position['direction'],
                                outcome=outcome,
                                profit=profit_pct
                            )
                        
                        # Update closed positions
                        closed_position['profit_pct'] = profit_pct
                        closed_position['outcome'] = outcome
                        self.closed_positions.append(closed_position)
                        
                        # Remove from active positions
                        del self.active_positions[symbol]
                        
                        self.logger.info(f"Closed position for {symbol}: {profit_pct:.2%} {'profit' if profit_pct > 0 else 'loss'}")
                        
            except Exception as e:
                self.logger.error(f"Position monitoring error for {symbol}: {e}")
    
    def check_exit_conditions(self, position, current_price):
        """Check if position should be closed"""
        # Check stop loss
        if position['direction'] == 'bullish' and current_price <= position['stop_loss']:
            return True
        elif position['direction'] == 'bearish' and current_price >= position['stop_loss']:
            return True
            
        # Check take profit
        if position['direction'] == 'bullish' and current_price >= position['take_profit']:
            return True
        elif position['direction'] == 'bearish' and current_price <= position['take_profit']:
            return True
            
        # Check time-based exit (e.g., after 24 hours)
        entry_time = datetime.fromisoformat(position['entry_time'])
        if datetime.now() - entry_time > timedelta(hours=24):
            return True
            
        return False
    
    async def auto_train(self):
        """Handle auto-training based on schedule"""
        current_time = datetime.now()
        hours_since_training = (current_time - self.last_training_time).total_seconds() / 3600
        
        if (self.config.auto_training['enabled'] and 
            hours_since_training >= self.config.auto_training['retrain_interval']):
            
            self.logger.info("Scheduled auto-training initiated")
            await self.auto_trainer.train_model()
            self.last_training_time = current_time
    
    async def rebalance_portfolio(self):
        """Rebalance portfolio based on strategy"""
        # Implementation for portfolio rebalancing
        pass
    
    async def generate_reports(self):
        """Generate performance reports"""
        if self.performance.should_report():
            report = self.performance.generate_report()
            self.logger.info(f"Portfolio Report:\n{report}")
    
    async def stop(self):
        """Stop portfolio management"""
        self.running = False
        await self.execution.close()
        self.logger.info("Portfolio manager stopped")