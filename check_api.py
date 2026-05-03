import json
from app import app

with app.test_client() as client:
    print('=== 测试 GET /api/experiments ===')
    response = client.get('/api/experiments')
    data = response.get_json()
    print(f'Status: {response.status_code}')
    print(f'Success: {data.get("success")}')
    print(f'Total count: {data.get("total_count")}')
    print(f'Available dates: {data.get("available_dates")}')
    print(f'Filtered count: {data.get("filtered_count")}')
    print()
    print('Experiments:')
    for exp in data.get('experiments', []):
        print(f"  - ID: {exp['id']}, Date: {exp['created_at'][:10]}, Original: {exp['original_equation'][:50]}...")
    print()
    
    print('=== 测试 GET /api/experiments?date=2026-05-01 ===')
    response2 = client.get('/api/experiments?date=2026-05-01')
    data2 = response2.get_json()
    print(f'Status: {response2.status_code}')
    print(f'Success: {data2.get("success")}')
    print(f'Filtered count: {data2.get("filtered_count")}')
    print(f'Available dates: {data2.get("available_dates")}')
