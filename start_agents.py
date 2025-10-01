#!/usr/bin/env python3
"""
Start both agents for the A2A text processing demo
"""

import subprocess
import sys
import time
import signal
import os
from loguru import logger


def start_agent(script_name, port):
    """Start an agent script"""
    try:
        process = subprocess.Popen([
            sys.executable, script_name
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        logger.info(f"Started {script_name} on port {port} (PID: {process.pid})")
        return process
    except Exception as e:
        logger.error(f"Failed to start {script_name}: {e}")
        return None


def main():
    """Start both agents"""
    logger.info("Starting A2A Text Processing Agents...")
    
    # Start both agents
    summarizer_process = start_agent("agent1_summarizer.py", 8001)
    sentiment_process = start_agent("agent2_sentiment.py", 8002)
    
    if not summarizer_process or not sentiment_process:
        logger.error("Failed to start one or more agents")
        return
    
    logger.info("Both agents started successfully!")
    logger.info("Summarizer Agent: http://localhost:8001")
    logger.info("Sentiment Analyzer Agent: http://localhost:8002")
    logger.info("Press Ctrl+C to stop all agents")
    
    try:
        # Wait for both processes
        while True:
            time.sleep(1)
            
            # Check if processes are still running
            if summarizer_process.poll() is not None:
                logger.error("Summarizer agent stopped unexpectedly")
                break
            if sentiment_process.poll() is not None:
                logger.error("Sentiment analyzer agent stopped unexpectedly")
                break
                
    except KeyboardInterrupt:
        logger.info("Stopping agents...")
        
        # Terminate both processes
        if summarizer_process:
            summarizer_process.terminate()
        if sentiment_process:
            sentiment_process.terminate()
        
        # Wait for graceful shutdown
        time.sleep(2)
        
        # Force kill if still running
        if summarizer_process and summarizer_process.poll() is None:
            summarizer_process.kill()
        if sentiment_process and sentiment_process.poll() is None:
            sentiment_process.kill()
        
        logger.info("All agents stopped")


if __name__ == "__main__":
    main()
