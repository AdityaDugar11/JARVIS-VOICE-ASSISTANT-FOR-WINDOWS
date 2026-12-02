"""Debug: Run main.py and capture full error traceback."""
import traceback
import sys
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, '.')

try:
    import asyncio
    from main import JarvisAssistant
    
    async def test_start():
        j = JarvisAssistant()
        await j.initialize()
        print("JARVIS initialized successfully!")
    
    asyncio.run(test_start())
except Exception as e:
    print(f"\n{'='*60}")
    print(f"ERROR TYPE: {type(e).__name__}")
    print(f"ERROR MSG: {e}")
    print(f"{'='*60}")
    traceback.print_exc()
    print(f"{'='*60}")
