# uv add typing langgraph

from typing import TypedDict
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    number: int

def double(state:State)->dict:
    boardNum = state["number"]
    newNum = boardNum * 2
    print("in double")
    print("newBoardNum: ",newNum)
    return {"number":newNum}

def finish(state:State)->dict:
    boardNum = state["number"]
    print("in finish")
    print(boardNum)
    return {"number":boardNum}

def decision(state:State)->str:
    boardNum = state["number"]
    if(boardNum>100):
        return "finish"
    return "double"

builder = StateGraph(State)
builder.add_node("double",double)
builder.add_node("finish",finish)

# entry point
builder.set_entry_point("double") # pass node
builder.add_conditional_edges(
    "double", # from node
    decision, # when to move 
    {
        "double":"double", # if double then go to double
        "finish":"finish" # if finish then go to finish
    }
)

builder.add_edge("finish",END) # after finish node go to end

graph=builder.compile()

# RUn
if __name__ == "__main__":
    result = graph.invoke({"number":5})
    print("final result: ",result)