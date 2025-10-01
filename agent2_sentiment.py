#!/usr/bin/env python3
"""
Agent 2: Sentiment Analyzer
Takes text and uses Ollama to analyze sentiment
"""

import httpx
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from loguru import logger
import uvicorn


class SentimentRequest(BaseModel):
    text: str


class SentimentResponse(BaseModel):
    text: str
    sentiment: str
    confidence: str
    explanation: str


class SentimentAgent:
    def __init__(self):
        self.ollama_url = "http://localhost:11434"
        self.model = "mistral"
    
    async def analyze_sentiment(self, text: str) -> dict:
        """Use Ollama to analyze sentiment"""
        try:
            prompt = f"""
            Analyze the sentiment of the following text. Respond with a JSON object containing:
            - sentiment: "positive", "negative", or "neutral"
            - confidence: "high", "medium", or "low"
            - explanation: a brief explanation of your analysis
            
            Text: {text}
            
            Response (JSON only):
            """
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.ollama_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": prompt,
                        "stream": False
                    }
                )
                response.raise_for_status()
                
                result = response.json()
                response_text = result.get("response", "").strip()
                
                # Parse JSON response
                try:
                    # Extract JSON if wrapped in markdown
                    if "```json" in response_text:
                        json_start = response_text.find("```json") + 7
                        json_end = response_text.find("```", json_start)
                        json_str = response_text[json_start:json_end].strip()
                    else:
                        json_str = response_text.strip()
                    
                    analysis = json.loads(json_str)
                    
                    return {
                        "sentiment": analysis.get("sentiment", "neutral"),
                        "confidence": analysis.get("confidence", "medium"),
                        "explanation": analysis.get("explanation", "No explanation provided")
                    }
                    
                except json.JSONDecodeError:
                    # Fallback: simple keyword-based sentiment detection
                    text_lower = text.lower()
                    positive_words = ["good", "great", "excellent", "amazing", "wonderful", "love", "like"]
                    negative_words = ["bad", "terrible", "awful", "hate", "dislike", "horrible"]
                    
                    positive_count = sum(1 for word in positive_words if word in text_lower)
                    negative_count = sum(1 for word in negative_words if word in text_lower)
                    
                    if positive_count > negative_count:
                        sentiment = "positive"
                    elif negative_count > positive_count:
                        sentiment = "negative"
                    else:
                        sentiment = "neutral"
                    
                    return {
                        "sentiment": sentiment,
                        "confidence": "low",
                        "explanation": "Fallback analysis based on keyword matching"
                    }
                
        except Exception as e:
            logger.error(f"Error calling Ollama: {e}")
            raise HTTPException(status_code=500, detail=f"Sentiment analysis failed: {str(e)}")


# Create FastAPI app
app = FastAPI(title="Sentiment Analyzer Agent", version="1.0.0")
agent = SentimentAgent()


@app.post("/analyze", response_model=SentimentResponse)
async def analyze_sentiment(request: SentimentRequest):
    """Analyze sentiment of the provided text"""
    logger.info(f"Received text for sentiment analysis (length: {len(request.text)})")
    
    analysis = await agent.analyze_sentiment(request.text)
    
    return SentimentResponse(
        text=request.text,
        sentiment=analysis["sentiment"],
        confidence=analysis["confidence"],
        explanation=analysis["explanation"]
    )


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "agent": "sentiment_analyzer"}


if __name__ == "__main__":
    logger.info("Starting Sentiment Analyzer Agent on port 8002")
    uvicorn.run(app, host="0.0.0.0", port=8002)
