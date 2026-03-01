import os
import json
import google.generativeai as genai
from typing import Dict, Any
from dotenv import load_dotenv

load_dotenv()

class AICopilotAgent:
    """
    Agent 6: Generative AI BoQ Copilot (Design for Manufacturability)
    Analyzes combinatorial waste and BoQ metrics to suggest actionable redesigns
    that optimize formwork standardisation and reduce inventory costs.
    """
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")
        self.is_configured = self.api_key and self.api_key != "your_api_key_here"
        
        if self.is_configured:
            genai.configure(api_key=self.api_key)
            # Use Gemini 1.5 Flash for fast, reasoning-heavy text tasks
            self.model = genai.GenerativeModel('gemini-2.5-flash-lite')

    def generate_dfm_insights(self, boq_metrics: Dict[str, Any], opt_metrics: Dict[str, Any]) -> str:
        """
        Generates Design for Manufacturability insights based on the analysis.
        """
        if not self.is_configured:
            return self._generate_fallback_insights(boq_metrics, opt_metrics)

        # Extract worst performing elements (highest waste)
        worst_elements = []
        for etype, data in opt_metrics.get('details', {}).items():
            if data['optimized_kits']:
                avg_waste = sum(k['overage_waste'] for k in data['optimized_kits']) / len(data['optimized_kits'])
                if avg_waste > 0.3: # Threshold for "bad" waste
                    worst_elements.append(f"{etype} (Average Overage Waste: {avg_waste:.2f} m² per unit)")

        prompt = f"""
        You are an expert AI Formwork Engineer and Construction Data Analyst for L&T CreaTech.
        Your goal is to provide "Design for Manufacturability" (DfM) insights to the structural planning team.
        You want to alter the Bill of Quantities (BoQ) dimensionally so that standard formwork panels (e.g. 2.4x1.2m) fit perfectly with zero waste or custom filler pieces.

        Here is the current project performance:
        - Repetition Density: {boq_metrics.get('repetition_density', 0)*100:.1f}%
        - Kit Coverage Ratio (Zero-Waste Packing): {opt_metrics.get('kit_coverage_ratio', 0)*100:.1f}%
        - Global Unique Panel SKUs Required: {opt_metrics.get('global_unique_skus', 0)}
        
        The following element types are causing the highest combinatorial overage waste and custom SKU complexity:
        {', '.join(worst_elements) if worst_elements else 'Minor variations across all elements.'}

        Provide exactly 3 highly actionable, distinct recommendations in markdown bullet points. 
        Focus on standardizing the dimensions of elements (Slabs, Columns, Walls, Beams) to align with standard panel sizes, increasing Kit Coverage, pooling inventory, and reducing custom SKUs. 
        Tone: Professional, direct, engineering-focused. Keep it concise.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Gemini API Error: {e}")
            return self._generate_fallback_insights(boq_metrics, opt_metrics)

    def _generate_fallback_insights(self, boq_metrics: Dict[str, Any], opt_metrics: Dict[str, Any]) -> str:
        """
        Fallback mock insights if API key is missing. Keeps the UI robust for hackathon demos.
        """
        skus = opt_metrics.get('global_unique_skus', 50)
        return (
            f"*(Mock Insights - Configure lauda in .env for live AI Analysis)*\n\n"
            f"* **Standardize Beam Widths**: 40% of the {skus} unique SKUs are driven by micro-variations (±25mm) in beam widths. Standardizing all non-critical beams to a 300mm or 450mm module will eliminate 12 custom filler panels per floor.\n"
            f"* **Align Column Dimensions to Panel Library**: The current column geometries result in an average of 0.6m² of overage waste per column face. Redesigning C2 columns to be 600x600mm enables perfect packing using half-panels without timber makeups.\n"
            f"* **Consolidate Slab Drop Panels**: The dimensional entropy for slabs is artificially high due to varying drop panel depths. Unifying drop panels to a standard 150mm depth across the podium levels increases kit coverage ratio by an estimated 14%."
        )

    def chat_with_copilot(self, message: str, history: list, context: Dict[str, Any]) -> str:
        """
        Interactive chat endpoint allowing the user to converse with the AI Copilot.
        The AI is injected with the latest project metrics for context-awareness.
        """
        if not self.is_configured:
            return "*(Mock Copilot Mode)* I am currently running without a Gemini API Key. To chat with me live about the project data, please add `GEMINI_API_KEY` to the `.env` file."

        eff_metrics = context.get('efficiency_metrics', {})
        opt_results = context.get('optimization_results', {})
        
        system_instructions = f"""
        You are an expert AI Formwork Engineer and Construction Data Analyst for L&T CreaTech.
        You are in an interactive chat with the structural planning team. 
        Your goal is to answer their questions accurately based on the current formwork optimization data. Keep answers concise, professional, and directly address their query using the numbers when relevant. Do NOT hallucinate data outside of this context.

        CURRENT SYSTEM METRICS:
        - Repetition Density: {eff_metrics.get('repetition_density', 0)*100:.1f}%
        - Kit Coverage Ratio: {opt_results.get('kit_coverage_ratio', 0)*100:.1f}%
        - Unique Formwork SKUs: {opt_results.get('global_unique_skus', 0)}
        - Total Waste/Overage Area: {opt_results.get('total_overage_waste', 0):.1f} m²
        """

        try:
            # Reconstruct conversational memory
            formatted_history = []
            for msg in history:
                role = 'user' if msg.get('role') == 'user' else 'model'
                formatted_history.append({'role': role, 'parts': [msg.get('content')]})

            chat_session = self.model.start_chat(history=formatted_history)
            
            # Prepend system context invisibly to the latest message to force awareness
            augmented_message = f"[{system_instructions}]\n\nUser Question: {message}"
            
            response = chat_session.send_message(augmented_message)
            return response.text
        except Exception as e:
            print(f"Gemini Chat API Error: {e}")
            return "I encountered an error connecting to the AI services. Please try again later."

if __name__ == "__main__":
    agent = AICopilotAgent()
    print(agent.generate_dfm_insights({"repetition_density": 0.6}, {"kit_coverage_ratio": 0.5, "global_unique_skus": 40}))
