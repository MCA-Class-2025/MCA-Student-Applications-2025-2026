import json, re
from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END

class AgentState(TypedDict, total=False):
    user_message: str
    context: str
    plan: dict
    response: str
    action: dict

class TravelAgent:
    def __init__(self, provider, rag):
        self.provider=provider; self.rag=rag
        graph=StateGraph(AgentState)
        graph.add_node('retrieve',self._retrieve)
        graph.add_node('respond',self._respond)
        graph.add_edge(START,'retrieve'); graph.add_edge('retrieve','respond'); graph.add_edge('respond',END)
        self.graph=graph.compile()

    def _retrieve(self,state):
        docs=self.rag.retrieve(state['user_message']) if self.rag else []
        context='\n'.join(d.page_content for d in docs)
        return {'context':context}

    def _respond(self,state):
        prompt=f'''You are TripEase's grounded travel assistant. Use ONLY the supplied retrieved dataset context and current plan. Do not invent names, prices, ratings, locations, events, or availability.\n\nCURRENT PLAN:\n{json.dumps(state.get('plan',{}),default=str)}\n\nRETRIEVED DATA:\n{state.get('context','No retrieved data.')}\n\nUSER REQUEST:\n{state['user_message']}\n\nReturn valid JSON with exactly these keys: response, action. action must be an object with type and parameters. Allowed action types: none, add_attraction, remove_attraction, change_hotel, reduce_budget, less_busy. If the request cannot be safely grounded, use type none and explain that the dataset does not contain enough evidence.'''
        raw=self.provider.generate(prompt)
        try:
            match=re.search(r'\{.*\}',raw,re.S)
            parsed=json.loads(match.group(0) if match else raw)
            return {'response':parsed.get('response',raw),'action':parsed.get('action',{'type':'none','parameters':{}})}
        except Exception:
            return {'response':raw,'action':{'type':'none','parameters':{}}}

    def invoke(self, message, plan):
        return self.graph.invoke({'user_message':message,'plan':plan})
