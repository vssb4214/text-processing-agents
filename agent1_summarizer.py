#!/usr/bin/env python3
"""
Agent 1: Text Summarizer
Takes long text and uses Ollama to create a summary
"""

import httpx
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from loguru import logger
import uvicorn


class SummarizeRequest(BaseModel):
    text: str
    max_length: int = 100


class SummarizeResponse(BaseModel):
    original_length: int
    summary: str
    summary_length: int


class SummarizerAgent:
    def __init__(self):
        self.ollama_url = "http://localhost:11434"
        self.model = "mistral"
    
    async def summarize_text(self, text: str, max_length: int = 100) -> str:
        """Use Ollama to summarize text"""
        try:
            prompt = f"""
            Summarize the following text in {max_length} words or less:
            
            {text}
            
            Summary:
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
                summary = result.get("response", "").strip()
                
                # Remove "Summary:" prefix if present
                if summary.startswith("Summary:"):
                    summary = summary[8:].strip()
                
                return summary
                
        except Exception as e:
            logger.error(f"Error calling Ollama: {e}")
            raise HTTPException(status_code=500, detail=f"Summarization failed: {str(e)}")


# Create FastAPI app
app = FastAPI(title="Text Summarizer Agent", version="1.0.0")
agent = SummarizerAgent()


@app.post("/summarize", response_model=SummarizeResponse)
async def summarize(request: SummarizeRequest):
    """Summarize the provided text"""
    logger.info(f"Received text to summarize (length: {len(request.text)})")
    
    summary = await agent.summarize_text(request.text, request.max_length)
    
    return SummarizeResponse(
        original_length=len(request.text),
        summary=summary,
        summary_length=len(summary)
    )


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "agent": "summarizer"}


if __name__ == "__main__":
    logger.info("Starting Text Summarizer Agent on port 8001")
    uvicorn.run(app, host="0.0.0.0", port=8001)
