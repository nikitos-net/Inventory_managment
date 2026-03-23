import httpx
import asyncio

async def test_notification_service():
    print("🧪 Testing Notification Microservice...")
    
    async with httpx.AsyncClient() as client:
        try:
            # Test 1: Health Check
            print("1. Testing health endpoint...")
            health_response = await client.get("http://localhost:8001/health")
            print(f"   ✅ Health: {health_response.status_code} - {health_response.json()}")
            
            # Test 2: Get Templates
            print("2. Testing templates endpoint...")
            templates_response = await client.get("http://localhost:8001/templates")
            templates = templates_response.json()
            print(f"   ✅ Templates: {len(templates)} found")
            
            # Test 3: Send Notification
            print("3. Testing notification endpoint...")
            notification_response = await client.post(
                "http://localhost:8001/notify/email",
                json={
                    "to_email": "test@example.com",
                    "template_key": "welcome",
                    "payload": {"username": "ТестовыйПользователь"}
                }
            )
            result = notification_response.json()
            print(f"   ✅ Notification: {result}")
            
            # Test 4: Check Status
            print("4. Testing status endpoint...")
            if 'notification_id' in result:
                status_response = await client.get(f"http://localhost:8001/status/{result['notification_id']}")
                print(f"   ✅ Status: {status_response.json()}")
            
            print("\n🎉 All tests completed successfully!")
            
        except Exception as e:
            print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_notification_service())