"""
Auto seed script to populate the database with sample inventory data
Run this script with: python seed_data_auto.py
"""

import os
import django
import sys

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'inventory_site.settings')
django.setup()

from django.contrib.auth.models import User
from inventory.models import Category, InvenotryItem

def main():
    print("\n" + "="*60)
    print("🌱 AUTO SEEDING DATABASE WITH SAMPLE DATA")
    print("="*60 + "\n")
    
    # Create or get demo user
    username = "demo"
    email = "demo@inventory.com"
    password = "demo1234"
    
    user, created = User.objects.get_or_create(
        username=username,
        defaults={
            'email': email,
            'is_staff': False,
            'is_superuser': False
        }
    )
    
    if created:
        user.set_password(password)
        user.save()
        print(f"✓ Created demo user: {username}")
        print(f"  Password: {password}")
    else:
        print(f"✓ Using existing user: {username}")
    
    print("\n📁 Creating Categories...")
    print("-" * 60)
    
    # Create categories
    categories_data = [
        'Electronics', 'Furniture', 'Stationery', 'Office Supplies',
        'Hardware', 'Software', 'Books', 'Tools'
    ]
    
    categories = {}
    for cat_name in categories_data:
        category, created = Category.objects.get_or_create(name=cat_name)
        categories[cat_name] = category
        status = "✓ Created" if created else "- Exists"
        print(f"{status}: {cat_name}")
    
    print(f"\n✓ Total categories: {len(categories)}")
    
    print("\n📦 Creating Inventory Items...")
    print("-" * 60)
    
    # Sample items data
    items_data = [
        # Electronics (some with low stock to trigger alerts)
        {'name': 'Laptop Dell XPS 15', 'quantity': 25, 'category': 'Electronics', 'threshold': 5},
        {'name': 'Wireless Mouse', 'quantity': 50, 'category': 'Electronics', 'threshold': 10},
        {'name': 'USB-C Cable', 'quantity': 8, 'category': 'Electronics', 'threshold': 15},  # LOW STOCK
        {'name': 'Monitor 27 inch', 'quantity': 15, 'category': 'Electronics', 'threshold': 5},
        {'name': 'Keyboard Mechanical', 'quantity': 30, 'category': 'Electronics', 'threshold': 10},
        {'name': 'Webcam HD', 'quantity': 3, 'category': 'Electronics', 'threshold': 5},  # LOW STOCK
        {'name': 'Headphones Bluetooth', 'quantity': 40, 'category': 'Electronics', 'threshold': 15},
        {'name': 'HDMI Cable', 'quantity': 60, 'category': 'Electronics', 'threshold': 20},
        
        # Furniture
        {'name': 'Office Chair Executive', 'quantity': 20, 'category': 'Furniture', 'threshold': 5},
        {'name': 'Standing Desk', 'quantity': 10, 'category': 'Furniture', 'threshold': 3},
        {'name': 'Filing Cabinet', 'quantity': 15, 'category': 'Furniture', 'threshold': 5},
        {'name': 'Conference Table', 'quantity': 5, 'category': 'Furniture', 'threshold': 2},
        {'name': 'Bookshelf', 'quantity': 2, 'category': 'Furniture', 'threshold': 3},  # LOW STOCK
        
        # Stationery
        {'name': 'Notebook A4', 'quantity': 150, 'category': 'Stationery', 'threshold': 30},
        {'name': 'Pen Blue', 'quantity': 200, 'category': 'Stationery', 'threshold': 50},
        {'name': 'Pen Red', 'quantity': 25, 'category': 'Stationery', 'threshold': 50},  # LOW STOCK
        {'name': 'Stapler', 'quantity': 25, 'category': 'Stationery', 'threshold': 10},
        {'name': 'Paper Clips Box', 'quantity': 45, 'category': 'Stationery', 'threshold': 10},
        {'name': 'Sticky Notes Pack', 'quantity': 60, 'category': 'Stationery', 'threshold': 20},
        {'name': 'Pencils HB', 'quantity': 180, 'category': 'Stationery', 'threshold': 50},
        
        # Office Supplies
        {'name': 'Printer Paper A4 (Ream)', 'quantity': 100, 'category': 'Office Supplies', 'threshold': 20},
        {'name': 'Toner Cartridge Black', 'quantity': 4, 'category': 'Office Supplies', 'threshold': 5},  # LOW STOCK
        {'name': 'Toner Cartridge Color', 'quantity': 12, 'category': 'Office Supplies', 'threshold': 5},
        {'name': 'Whiteboard Marker', 'quantity': 35, 'category': 'Office Supplies', 'threshold': 10},
        {'name': 'File Folders', 'quantity': 80, 'category': 'Office Supplies', 'threshold': 20},
        {'name': 'Envelopes A4', 'quantity': 120, 'category': 'Office Supplies', 'threshold': 30},
        
        # Hardware
        {'name': 'Screwdriver Set', 'quantity': 10, 'category': 'Hardware', 'threshold': 3},
        {'name': 'Hammer', 'quantity': 8, 'category': 'Hardware', 'threshold': 3},
        {'name': 'Drill Machine', 'quantity': 6, 'category': 'Hardware', 'threshold': 2},
        {'name': 'Measuring Tape', 'quantity': 15, 'category': 'Hardware', 'threshold': 5},
        {'name': 'Pliers', 'quantity': 12, 'category': 'Hardware', 'threshold': 5},
        
        # Software
        {'name': 'Microsoft Office License', 'quantity': 50, 'category': 'Software', 'threshold': 10},
        {'name': 'Adobe Creative Cloud', 'quantity': 20, 'category': 'Software', 'threshold': 5},
        {'name': 'Antivirus License', 'quantity': 45, 'category': 'Software', 'threshold': 10},
        {'name': 'Zoom Pro Account', 'quantity': 30, 'category': 'Software', 'threshold': 10},
        
        # Books
        {'name': 'Python Programming Guide', 'quantity': 25, 'category': 'Books', 'threshold': 5},
        {'name': 'Django Web Development', 'quantity': 18, 'category': 'Books', 'threshold': 5},
        {'name': 'Business Management', 'quantity': 12, 'category': 'Books', 'threshold': 5},
        {'name': 'Data Science Handbook', 'quantity': 8, 'category': 'Books', 'threshold': 5},
        
        # Tools
        {'name': 'Label Maker', 'quantity': 7, 'category': 'Tools', 'threshold': 3},
        {'name': 'Paper Shredder', 'quantity': 1, 'category': 'Tools', 'threshold': 2},  # LOW STOCK
        {'name': 'Laminator Machine', 'quantity': 4, 'category': 'Tools', 'threshold': 2},
        {'name': 'Calculator Scientific', 'quantity': 20, 'category': 'Tools', 'threshold': 5},
    ]
    
    created_count = 0
    low_stock_count = 0
    
    for item_data in items_data:
        category = categories[item_data['category']]
        
        item, created = InvenotryItem.objects.get_or_create(
            name=item_data['name'],
            user=user,
            defaults={
                'quantity': item_data['quantity'],
                'category': category,
                'low_stock_threshold': item_data['threshold']
            }
        )
        
        if created:
            created_count += 1
            if item.is_low_stock:
                low_stock_count += 1
                status = "🔴 LOW"
            else:
                status = "🟢 OK"
            print(f"{status} {item.name} - Qty: {item.quantity}")
    
    # Summary
    total_items = InvenotryItem.objects.filter(user=user).count()
    total_quantity = sum(item.quantity for item in InvenotryItem.objects.filter(user=user))
    all_low_stock = [item for item in InvenotryItem.objects.filter(user=user) if item.is_low_stock]
    
    print("\n" + "="*60)
    print("✅ SEEDING COMPLETED!")
    print("="*60)
    print(f"📊 Summary:")
    print(f"   • Categories: {len(categories)}")
    print(f"   • Items Created: {created_count}")
    print(f"   • Total Items: {total_items}")
    print(f"   • Low Stock Items: {len(all_low_stock)}")
    print(f"   • Total Units: {total_quantity}")
    
    print(f"\n👤 Login Credentials:")
    print(f"   Username: {username}")
    print(f"   Password: {password}")
    
    print("\n🎉 Database is ready! Start the server and login to see:")
    print("   • Beautiful dashboard with charts")
    print("   • Category pie chart visualization")
    print("   • Stock levels bar chart")
    print("   • Low stock alerts")
    print("   • All features working with real data!")
    print("="*60 + "\n")

if __name__ == '__main__':
    main()
