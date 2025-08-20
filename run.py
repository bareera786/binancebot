#!/usr/bin/env python3
"""
Professional Multi-Coin Trading Bot
"""

import asyncio
import sys
import os
import threading
from datetime import datetime
from core.portfolio_manager import PortfolioManager
from utils.logger import setup_logger
from config.config import Config

class TradingBot:
    def __init__(self):
        self.config = Config()
        self.logger = setup_logger('main')
        self.portfolio = None
        self.running = False
        
    async def initialize(self):
        """Initialize all components"""
        try:
            self.logger.info("Initializing Professional Trading Bot")
            self.portfolio = PortfolioManager()
            await self.portfolio.initialize()
            return True
        except Exception as e:
            self.logger.error(f"Initialization failed: {e}", exc_info=True)
            return False
    
    def start_web_dashboard(self):
        """Start the web dashboard"""
        if not self.config.web_enabled:
            self.logger.info("Web dashboard is disabled in config")
            return
            
        try:
            from web.dashboard import create_dashboard
            self.logger.info("Starting web dashboard")
            
            # Create dashboard function - pass the auto_trainer as training_manager
            dashboard_server = create_dashboard(self.portfolio, self.portfolio.auto_trainer, self.config)
            
            # Run dashboard in a separate thread
            dashboard_thread = threading.Thread(target=dashboard_server, daemon=True)
            dashboard_thread.start()
            
            self.logger.info(f"Web dashboard available at http://{self.config.web_host}:{self.config.web_port}")
        except ImportError as e:
            self.logger.error(f"Failed to import web dashboard: {e}")
            self.logger.info("Install web dependencies: pip install flask waitress")
        except Exception as e:
            self.logger.error(f"Web dashboard failed: {e}", exc_info=True)
    
    async def start(self):
        """Start the trading bot"""
        if not await self.initialize():
            self.logger.error("Failed to initialize bot. Shutting down.")
            return
            
        self.running = True
        
        # Start web dashboard
        self.start_web_dashboard()
        
        self.logger.info("Trading Bot is now running")
        self.logger.info("Press Ctrl+C to stop")
        
        try:
            await self.portfolio.start()
        except KeyboardInterrupt:
            self.logger.info("Shutdown signal received")
        except Exception as e:
            self.logger.error(f"Critical error: {e}", exc_info=True)
        finally:
            await self.shutdown()
    
    async def shutdown(self):
        """Graceful shutdown"""
        if not self.running:
            return
            
        self.logger.info("Shutting down trading bot...")
        self.running = False
        
        if self.portfolio:
            await self.portfolio.stop()
            
        self.logger.info("Shutdown complete")

async def main():
    print("\n" + "="*50)
    print("PROFESSIONAL CRYPTO TRADING BOT")
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*50)
    
    bot = TradingBot()
    await bot.start()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nManual shutdown requested - Goodbye!")
    except Exception as e:
        print(f"\nCRITICAL FAILURE: {e}")
        sys.exit(1)