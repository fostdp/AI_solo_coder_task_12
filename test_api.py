import json
from database import get_all_experiments, get_available_dates

print('=== 测试数据库函数 ===')
print(f'可用日期: {get_available_dates()}')
print()

print('=== 所有记录 ===')
experiments = get_all_experiments()
for exp in experiments:
    print(f"ID: {exp['id']}")
    print(f"  创建时间: {exp['created_at']}")
    print(f"  原始方程式: {exp['original_equation']}")
    print(f"  配平后: {exp['balanced_equation']}")
    print()

print('=== 测试日期格式化 ===')
dates = get_available_dates()
for d in dates:
    print(f'  原始日期字符串: {d}')
    from datetime import datetime
    try:
        date_obj = datetime.strptime(d + 'T00:00:00', '%Y-%m-%dT%H:%M:%S')
        year = date_obj.year
        month = str(date_obj.month).zfill(2)
        day = str(date_obj.day).zfill(2)
        weekDays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
        weekDay = weekDays[date_obj.weekday() + 1]  # +1 因为 Python 周一是0
        print(f'  格式化后: {year}年{month}月{day}日 {weekDay}')
    except Exception as e:
        print(f'  格式化错误: {e}')
