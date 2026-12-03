"""
Seed script to populate the database with sample inventory data
Run this script with: python seed_data.py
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

def create_categories():
    """Create sample categories"""
    categories_data = [
        'Electronics',
        'Furniture',
        'Stationery',
        'Office Supplies',
        'Hardware',
        'Software',
        'Books',
        'Tools'
    ]
    
    categories = []
    for cat_name in categories_data:
        category, created = Category.objects.get_or_create(name=cat_name)
        categories.append(category)
        if created:
            print(f"✓ Created category: {cat_name}")
        else:
            print(f"- Category already exists: {cat_name}")
    
    return categories

def create_sample_items(user, categories):
    """Create sample inventory items"""
    items_data = [
        # Electronics
        {'name': 'Laptop Dell XPS 15', 'quantity': 25, 'category': 'Electronics', 'threshold': 5},
        {'name': 'Wireless Mouse', 'quantity': 50, 'category': 'Electronics', 'threshold': 10},
        {'name': 'USB-C Cable', 'quantity': 8, 'category': 'Electronics', 'threshold': 15},
        {'name': 'Monitor 27 inch', 'quantity': 15, 'category': 'Electronics', 'threshold': 5},
        {'name': 'Keyboard Mechanical', 'quantity': 30, 'category': 'Electronics', 'threshold': 10},
        {'name': 'Webcam HD', 'quantity': 12, 'category': 'Electronics', 'threshold': 5},
        {'name': 'Headphones Bluetooth', 'quantity': 40, 'category': 'Electronics', 'threshold': 15},
        
        # Furniture
        {'name': 'Office Chair Executive', 'quantity': 20, 'category': 'Furniture', 'threshold': 5},
        {'name': 'Standing Desk', 'quantity': 10, 'category': 'Furniture', 'threshold': 3},
        {'name': 'Filing Cabinet', 'quantity': 15, 'category': 'Furniture', 'threshold': 5},
        {'name': 'Conference Table', 'quantity': 5, 'category': 'Furniture', 'threshold': 2},
        {'name': 'Bookshelf', 'quantity': 8, 'category': 'Furniture', 'threshold': 3},
        
        # Stationery
        {'name': 'Notebook A4', 'quantity': 150, 'category': 'Stationery', 'threshold': 30},
        {'name': 'Pen Blue', 'quantity': 200, 'category': 'Stationery', 'threshold': 50},
        {'name': 'Pen Red', 'quantity': 180, 'category': 'Stationery', 'threshold': 50},
        {'name': 'Stapler', 'quantity': 25, 'category': 'Stationery', 'threshold': 10},
        {'name': 'Paper Clips Box', 'quantity': 45, 'category': 'Stationery', 'threshold': 10},
        {'name': 'Sticky Notes Pack', 'quantity': 60, 'category': 'Stationery', 'threshold': 20},
        
        # Office Supplies
        {'name': 'Printer Paper A4 (Ream)', 'quantity': 100, 'category': 'Office Supplies', 'threshold': 20},
        {'name': 'Toner Cartridge Black', 'quantity': 15, 'category': 'Office Supplies', 'threshold': 5},
        {'name': 'Toner Cartridge Color', 'quantity': 12, 'category': 'Office Supplies', 'threshold': 5},
        {'name': 'Whiteboard Marker', 'quantity': 35, 'category': 'Office Supplies', 'threshold': 10},
        {'name': 'File Folders', 'quantity': 80, 'category': 'Office Supplies', 'threshold': 20},
        
        # Hardware
        {'name': 'Screwdriver Set', 'quantity': 10, 'category': 'Hardware', 'threshold': 3},
        {'name': 'Hammer', 'quantity': 8, 'category': 'Hardware', 'threshold': 3},
        {'name': 'Drill Machine', 'quantity': 6, 'category': 'Hardware', 'threshold': 2},
        {'name': 'Measuring Tape', 'quantity': 15, 'category': 'Hardware', 'threshold': 5},
        
        # Software
        {'name': 'Microsoft Office License', 'quantity': 50, 'category': 'Software', 'threshold': 10},
        {'name': 'Adobe Creative Cloud', 'quantity': 20, 'category': 'Software', 'threshold': 5},
        {'name': 'Antivirus License', 'quantity': 45, 'category': 'Software', 'threshold': 10},
        
        # Books
        {'name': 'Python Programming Guide', 'quantity': 25, 'category': 'Books', 'threshold': 5},
        {'name': 'Django Web Development', 'quantity': 18, 'category': 'Books', 'threshold': 5},
        {'name': 'Business Management Handbook', 'quantity': 12, 'category': 'Books', 'threshold': 5},
        
        # Tools
        {'name': 'Label Maker', 'quantity': 7, 'category': 'Tools', 'threshold': 3},
        {'name': 'Paper Shredder', 'quantity': 5, 'category': 'Tools', 'threshold': 2},
        {'name': 'Laminator Machine', 'quantity': 4, 'category': 'Tools', 'threshold': 2},
    ]
    
    # Get category objects
    category_dict = {cat.name: cat for cat in categories}
    
    created_count = 0
    for item_data in items_data:
        category_name = item_data['category']
        category = category_dict.get(category_name)
        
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
            status = "🔴 LOW STOCK" if item.is_low_stock else "🟢 In Stock"
            print(f"✓ Created item: {item.name} - Qty: {item.quantity} {status}")
        else:
            print(f"- Item already exists: {item.name}")
    
    return created_count

def main():
    print("\n" + "="*60)
    print("🌱 SEEDING DATABASE WITH SAMPLE DATA")
    print("="*60 + "\n")
    
    # Get or create a user
    username = input("Enter username for items (default: admin): ").strip() or "admin"
    
    try:
        user = User.objects.get(username=username)
        print(f"✓ Found user: {username}\n")
    except User.DoesNotExist:
        print(f"❌ User '{username}' does not exist.")
        create_user = input("Would you like to create this user? (y/n): ").strip().lower()
        
        if create_user == 'y':
            email = input("Enter email: ").strip()
            password = input("Enter password: ").strip()
            
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )
            print(f"✓ Created user: {username}\n")
        else:
            print("❌ Cannot proceed without a user. Exiting.")
            return
    
    # Create categories
    print("\n📁 Creating Categories...")
    print("-" * 60)
    categories = create_categories()
    print(f"\n✓ Total categories: {len(categories)}")
    
    # Create items
    print("\n📦 Creating Inventory Items...")
    print("-" * 60)
    created_count = create_sample_items(user, categories)
    
    # Summary
    print("\n" + "="*60)
    print("✅ SEEDING COMPLETED!")
    print("="*60)
    print(f"📊 Summary:")
    print(f"   • Categories: {len(categories)}")
    print(f"   • Items Created: {created_count}")
    print(f"   • User: {username}")
    
    # Statistics
    total_items = InvenotryItem.objects.filter(user=user).count()
    low_stock_items = [item for item in InvenotryItem.objects.filter(user=user) if item.is_low_stock]
    
    print(f"\n📈 Inventory Statistics:")
    print(f"   • Total Items: {total_items}")
    print(f"   • Low Stock Items: {len(low_stock_items)}")
    print(f"   • Total Quantity: {sum(item.quantity for item in InvenotryItem.objects.filter(user=user))}")
    
    print("\n🎉 You can now login and see the data visualization!")
    print(f"   Username: {username}")
    print("="*60 + "\n")

if __name__ == '__main__':
    main()
