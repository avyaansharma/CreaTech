from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import sys

# Ensure backend can import agents
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.design_parsing_agent import DesignParsingAgent
from agents.analytics_agent import AnalyticsAgent
from agents.optimization_agent import OptimizationAgent
from agents.demand_agent import DemandAgent
from agents.inventory_agent import InventoryAgent
from utils.data_generator import generate_mock_bim_data, save_to_csv

app = FastAPI(title="L&T CreaTech API")

# Allow Next.js frontend to communicate with Python backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SimulationParams(BaseModel):
    num_floors: int = 15
    elements_per_floor: int = 60
    floor_cycle_weeks: int = 2
    overlap_factor: float = 0.5
    cure_weeks: int = 1

from agents.ai_copilot_agent import AICopilotAgent

# Wrap pipeline inside the endpoint to regenerate dynamic AI insights
def run_pipeline(path, params: SimulationParams):
    # Agent 1
    parser = DesignParsingAgent(path)
    boq_df = parser.generate_boq()
    
    # Agent 2
    analytics = AnalyticsAgent(path)
    eff_metrics = analytics.run_efficiency_analysis()
    
    # Agent 3
    optimizer = OptimizationAgent(path)
    opt_results = optimizer.optimize_kits()
    
    # Agent 4
    demand_agent = DemandAgent(boq_df)
    demand_df = demand_agent.simulate_advanced_demand(
        floor_cycle_weeks=params.floor_cycle_weeks, 
        overlap_factor=params.overlap_factor, 
        cure_weeks=params.cure_weeks
    )
    
    # Agent 5
    inv_agent = InventoryAgent(demand_df, eff_metrics)
    inv_metrics = inv_agent.calculate_risk_adjusted_metrics()
    
    # Agent 6 - AI Copilot
    ai_copilot = AICopilotAgent()
    dfm_insights = ai_copilot.generate_dfm_insights(eff_metrics, opt_results)
    
    # Format BoQ for JSON
    boq_list = boq_df.to_dict(orient='records')
    
    return {
        "boq": boq_list,
        "efficiency_metrics": eff_metrics,
        "optimization_results": opt_results,
        "inventory_metrics": inv_metrics,
        "ai_insights": dfm_insights,
        "total_volume_m3": float(boq_df['Volume'].sum()),
        "total_area_m2": float(boq_df['Formwork_Area'].sum())
    }

@app.post("/api/simulate")
def simulate(params: SimulationParams):
    data_path = "data/mock_bim_data.csv"
    
    # Generate new data based on params to make it dynamic
    elements = generate_mock_bim_data(params.num_floors, params.elements_per_floor)
    save_to_csv(elements, data_path)
    
    # Run the pipeline
    results = run_pipeline(data_path, params)
    return {"status": "success", "data": results}

from typing import List, Dict, Any

class ChatRequest(BaseModel):
    message: str
    history: List[Dict[str, str]]
    context: Dict[str, Any]

@app.post("/api/chat")
def chat(request: ChatRequest):
    ai_copilot = AICopilotAgent()
    response = ai_copilot.chat_with_copilot(request.message, request.history, request.context)
    return {"status": "success", "response": response}

@app.get("/api/health")
def health_check():
    return {"status": "ok", "service": "L&T CreaTech Engine"}
