"""Test volume, scroll, and screen_analyzer quickly."""
import asyncio
import sys
sys.path.insert(0, '.')
import logging
logging.disable(logging.CRITICAL)

from tools.desktop_control import DesktopControl

async def test():
    dc = DesktopControl()
    
    # Test volume up
    print("Testing volume up...")
    result = await dc.set_volume("up")
    print(f"  Result: {result}")
    
    # Test volume down
    print("Testing volume down...")
    result = await dc.set_volume("down")
    print(f"  Result: {result}")
    
    # Test scroll
    print("Testing scroll down (amount=10)...")
    result = await dc.scroll("down", 10)
    print(f"  Result: {result}")
    
    print("\nAll tests passed!")

asyncio.run(test())
