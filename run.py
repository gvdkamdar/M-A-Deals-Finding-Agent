import os, sys
from dotenv import load_dotenv
from agent.graph import build_graph

load_dotenv()

def main():
    prompt = sys.argv[1] if len(sys.argv) > 1 else "Get deals for JPMC in tech from 2023-2025"
    g = build_graph()
    result = g.compile().invoke({"prompt": prompt})
    print(result.get("markdown",""))

if __name__ == "__main__":
    main()