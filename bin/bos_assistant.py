#!/usr/bin/env python3
"""
BOS Assistant - Natural Language CLI Interface

Usage:
    bos_assistant.py "query"
    bos_assistant.py --interactive
    bos_assistant.py --status
"""

import sys
import asyncio
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from organs.D_Logos.organs.llm_intelligent_assistant import LLMIntelligentAssistant


async def main():
    parser = argparse.ArgumentParser(description='B-OS Intelligent Assistant')
    parser.add_argument('query', nargs='?', help='Natural language query')
    parser.add_argument('-i', '--interactive', action='store_true', 
                       help='Interactive mode')
    parser.add_argument('--status', action='store_true',
                       help='Show assistant status')
    
    args = parser.parse_args()
    
    assistant = LLMIntelligentAssistant()
    
    if not await assistant.initialize():
        print("Failed to initialize assistant", file=sys.stderr)
        sys.exit(1)
    
    if args.status:
        print("B-OS Assistant Status:")
        print(f"  Provider: {assistant.llm_provider}")
        print(f"  Model: {assistant.model_name}")
        print(f"  Initialized: {assistant._initialized}")
        print(f"  Queries processed: {assistant._performance_stats['queries_processed']}")
        print(f"  Avg response time: {assistant._performance_stats['avg_response_time']:.3f}s")
        return
    
    if args.interactive:
        print("🤖 B-OS Intelligent Assistant")
        print("Type 'exit' or 'quit' to exit\n")
        
        while True:
            try:
                query = input("You: ").strip()
                if query.lower() in ('exit', 'quit'):
                    break
                if not query:
                    continue
                
                result = await assistant.process_query(query)
                
                if result.get('success'):
                    print(f"\nAssistant: {result['response']}\n")
                    
                    if result.get('suggestions'):
                        print("Suggested commands:")
                        for i, sug in enumerate(result['suggestions'][:3], 1):
                            print(f"  {i}. {sug['command']}")
                            print(f"     {sug['description']} (confidence: {sug['confidence']:.0%})")
                        print()
                else:
                    print(f"\nError: {result.get('error', 'Unknown error')}\n")
                    
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except EOFError:
                break
    
    elif args.query:
        result = await assistant.process_query(args.query)
        
        if result.get('success'):
            print(result['response'])
            
            if result.get('suggestions'):
                print("\nSuggested commands:")
                for sug in result['suggestions'][:3]:
                    print(f"  - {sug['command']}: {sug['description']}")
        else:
            print(f"Error: {result.get('error', 'Unknown error')}", file=sys.stderr)
            sys.exit(1)
    else:
        parser.print_help()


if __name__ == '__main__':
    asyncio.run(main())
