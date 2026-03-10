# Architectural Decision Log

### 1. Separation of Concerns (MVC-like)
**Decision**: Split the agent into distinct layers: integration, data processing, LLM logic, and UI.
**Reasoning**: Real-world data is messy. If we fed raw data directly to the LLM, we would quickly exhaust token limits and experience hallucinations or math errors. By separating the logic, we maintain deterministic metric calculation (via Pandas) and use the LLM solely for what it excels at: intent extraction and natural language generation.

### 2. Dual-LLM Call Architecture
**Decision**: The system uses two separate LLM calls per query.
**Reasoning**: 
1. The first call acts as a strict "router/interpreter" to output structured JSON representing the user's intent.
2. The agent takes that intent, calculates the exact mathematical answer via Pandas.
3. The second call takes the computed analytical data and converses it back to the user seamlessly.
This completely prevents the LLM from hallucinating math results.

### 3. Graceful CSV Fallback
**Decision**: Programmatic failover to `Deal_funnel_Data.csv` or `Work_Order_Tracker_Data.csv`.
**Reasoning**: API tokens expire, and cloud environments change. To ensure the prototype is always demonstratable, if Monday.com network calls fail, the system instantly loads the provided local data files.

### 4. Custom Streamlit Styling
**Decision**: Injecting raw CSS (`style.css`) via `unsafe_allow_html=True`.
**Reasoning**: Default Streamlit is highly functional but basic. To meet the requirement for a "super and amazing" UI that feels like a real SaaS chatbot, CSS overrides were necessary to apply dark-themes, gradients, animations, and rounded user-chat bubbles.
