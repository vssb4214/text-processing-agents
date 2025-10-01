#!/usr/bin/env python3
"""
Demo Client for A2A Text Processing Pipeline
Orchestrates communication between Summarizer and Sentiment Analyzer agents
"""

import asyncio
import httpx
from loguru import logger
import sys


class A2ADemo:
    def __init__(self):
        self.http_client = httpx.AsyncClient(timeout=30.0)
        self.summarizer_url = "http://localhost:8001"
        self.sentiment_url = "http://localhost:8002"
    
    async def check_agents(self):
        """Check if both agents are running"""
        logger.info("Checking if agents are running...")
        
        try:
            # Check summarizer agent
            response = await self.http_client.get(f"{self.summarizer_url}/health")
            if response.status_code == 200:
                logger.info("Summarizer Agent is running")
            else:
                logger.error("Summarizer Agent health check failed")
                return False
        except Exception as e:
            logger.error(f"Summarizer Agent is not reachable: {e}")
            return False
        
        try:
            # Check sentiment agent
            response = await self.http_client.get(f"{self.sentiment_url}/health")
            if response.status_code == 200:
                logger.info("Sentiment Analyzer Agent is running")
            else:
                logger.error("Sentiment Analyzer Agent health check failed")
                return False
        except Exception as e:
            logger.error(f"Sentiment Analyzer Agent is not reachable: {e}")
            return False
        
        logger.info("All agents are running!")
        return True
    
    async def run_pipeline(self, text: str):
        """Run the complete A2A pipeline"""
        logger.info("Starting A2A Text Processing Pipeline")
        logger.info(f"Input text length: {len(text)} characters")
        
        # Step 1: Summarize the text
        logger.info("\n" + "="*50)
        logger.info("Step 1: Summarizing text...")
        
        try:
            response = await self.http_client.post(
                f"{self.summarizer_url}/summarize",
                json={"text": text, "max_length": 100}
            )
            response.raise_for_status()
            
            summary_result = response.json()
            summary = summary_result["summary"]
            
            logger.info(f"Summary created ({summary_result['summary_length']} chars)")
            logger.info(f"Summary: {summary}")
            
        except Exception as e:
            logger.error(f"Summarization failed: {e}")
            return False
        
        # Step 2: Analyze sentiment of the summary
        logger.info("\n" + "="*50)
        logger.info("Step 2: Analyzing sentiment...")
        
        try:
            response = await self.http_client.post(
                f"{self.sentiment_url}/analyze",
                json={"text": summary}
            )
            response.raise_for_status()
            
            sentiment_result = response.json()
            
            logger.info("Sentiment analysis completed")
            logger.info(f"Sentiment: {sentiment_result['sentiment'].upper()}")
            logger.info(f"Confidence: {sentiment_result['confidence']}")
            logger.info(f"Explanation: {sentiment_result['explanation']}")
            
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            return False
        
        # Final result
        logger.info("\n" + "="*50)
        logger.info("A2A Pipeline Results:")
        logger.info(f"Original text: {len(text)} characters")
        logger.info(f"Summary: {summary}")
        logger.info(f"Sentiment: {sentiment_result['sentiment'].upper()}")
        logger.info(f"Confidence: {sentiment_result['confidence']}")
        
        return True
    
    async def run_demo(self):
        """Run the demo with sample text"""
        # Check if agents are running
        if not await self.check_agents():
            logger.error("Please start both agents first!")
            logger.info("Run: python start_agents.py")
            return
        
        # Sample text for the demo
        sample_text = """
        Artificial Intelligence (AI) has emerged as one of the most transformative technologies of the 21st century. 
        From virtual assistants like Siri and Alexa to self-driving cars and medical diagnosis systems, AI is 
        revolutionizing how we live and work. Machine learning algorithms can now process vast amounts of data 
        to identify patterns and make predictions with remarkable accuracy. Deep learning, a subset of AI, has 
        enabled breakthroughs in image recognition, natural language processing, and speech synthesis. 
        Companies across industries are investing heavily in AI to improve efficiency, reduce costs, and 
        create new products and services. However, the rapid advancement of AI also raises important questions 
        about job displacement, privacy, and ethical considerations. As AI continues to evolve, it will be 
        crucial to ensure that these technologies are developed and deployed responsibly for the benefit of 
        all humanity.
        """
        
        success = await self.run_pipeline(sample_text)
        
        if success:
            logger.info("\nDemo completed successfully!")
        else:
            logger.error("\nDemo failed. Check the logs above.")
    
    async def close(self):
        """Clean up resources"""
        await self.http_client.aclose()


async def main():
    """Main function"""
    demo = A2ADemo()
    
    try:
        await demo.run_demo()
    except KeyboardInterrupt:
        logger.info("Demo interrupted by user")
    except Exception as e:
        logger.error(f"Demo failed: {e}")
    finally:
        await demo.close()


if __name__ == "__main__":
    # Configure logging
    logger.remove()
    logger.add(
        sys.stdout,
        format="<green>{time:HH:mm:ss}</green> | <cyan>{message}</cyan>",
        level="INFO"
    )
    
    # Run demo
    asyncio.run(main())
