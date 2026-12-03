# Inventory Management System

A comprehensive Django-based Inventory Management System with advanced features for tracking products, managing stock levels, analyzing data, and generating reports.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Django](https://img.shields.io/badge/Django-5.0-green)
![Bootstrap](https://img.shields.io/badge/Bootstrap-5.0-purple)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🚀 Features

### Core Functionality
- ✅ **User Authentication** - Secure login and signup system
- ✅ **Product Management** - Add, edit, delete inventory items
- ✅ **Category Organization** - Organize items by categories
- ✅ **Stock Tracking** - Real-time inventory quantity tracking

### Advanced Features
- 🔍 **Search & Filtering**
  - Search items by name
  - Filter by category
  - Filter by stock status (Low Stock / In Stock)
  - Sort by name, quantity, or date added

- 📊 **Dashboard Analytics**
  - Total items count
  - Total quantity across inventory
  - Low stock items counter
  - Interactive pie chart showing items by category
  - Real-time statistics cards

- 🔔 **Low Stock Alerts**
  - Customizable threshold per item
  - Visual warnings on dashboard
  - Dedicated low stock items section
  - Color-coded status badges

- 📤 **Export Functionality**
  - Export to CSV format
  - Export to Excel (.xlsx) with color coding
  - Generate PDF reports with professional styling

- 📥 **Import Functionality**
  - Bulk import from CSV files
  - Data validation and error reporting
  - Auto-create categories
  - Downloadable CSV template

### User Interface
- 🎨 Modern Bootstrap 5 design with Minty theme
- 📱 Fully responsive mobile-friendly layout
- 🎯 Intuitive navigation
- 💡 Visual indicators and icons
- 🌈 Color-coded status badges

## 🛠️ Tech Stack

**Backend:**
- Python 3.12
- Django 5.0
- SQLite (default) / PostgreSQL (production ready)

**Frontend:**
- HTML5, CSS3, JavaScript
- Bootstrap 5 (Minty theme)
- Bootstrap Icons
- Chart.js for data visualization

**Libraries:**
- openpyxl - Excel file generation
- reportlab - PDF report generation
- Pillow - Image processing

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment (recommended)

## 🔧 Installation

1. **Clone the repository**
```bash
git clone https://github.com/byte-of-yoni/inventory-django.git
cd inventory-django
```

2. **Create and activate virtual environment**
```bash
# On Linux/Mac
python3 -m venv inventoryvenv
source inventoryvenv/bin/activate

# On Windows
python -m venv inventoryvenv
inventoryvenv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install django openpyxl reportlab pillow
```

4. **Navigate to project directory**
```bash
cd inventorySite
```

5. **Run migrations**
```bash
python manage.py migrate
```

6. **Create a superuser (admin)**
```bash
python manage.py createsuperuser
```

7. **Run the development server**
```bash
python manage.py runserver
```

8. **Access the application**
- Open your browser and go to: `http://127.0.0.1:8000`
- Admin panel: `http://127.0.0.1:8000/admin`

## 📖 Usage Guide

### Getting Started
1. **Sign Up** - Create a new account or login with existing credentials
2. **Add Categories** - Set up product categories via Django admin panel
3. **Add Items** - Start adding inventory items with quantities and thresholds
4. **Monitor Dashboard** - View analytics and track low stock items

### Managing Items
- **Add Item**: Click "Add New Item" button on dashboard
- **Edit Item**: Click "Edit" button next to any item
- **Delete Item**: Click "Delete" button (confirmation required)
- **Set Low Stock Threshold**: Configure alert level for each item

### Using Search & Filters
- Use the search bar to find items by name
- Filter by category using the dropdown
- Filter by stock status (Low Stock/In Stock)
- Sort results by various criteria

### Importing Data
1. Click "Import CSV" button
2. Download the CSV template if needed
3. Fill in item data (name, quantity, category, threshold)
4. Upload the CSV file
5. Review import results

### Exporting Data
- **CSV Export**: Simple spreadsheet format
- **Excel Export**: Styled workbook with color coding
- **PDF Report**: Professional report with statistics and tables

## 📊 Database Schema

### Models

**InvenotryItem**
- `name` - Item name (CharField)
- `quantity` - Current stock quantity (IntegerField)
- `category` - Foreign key to Category (optional)
- `low_stock_threshold` - Alert threshold (IntegerField, default: 10)
- `date_created` - Creation timestamp (DateTimeField)
- `user` - Foreign key to User

**Category**
- `name` - Category name (CharField)

## 🎨 Screenshots

### Dashboard with Analytics
![Dashboard](https://via.placeholder.com/800x400?text=Dashboard+Screenshot)

### Search and Filtering
![Search](https://via.placeholder.com/800x400?text=Search+%26+Filter+Screenshot)

### PDF Report
![PDF](https://via.placeholder.com/800x400?text=PDF+Report+Screenshot)

## 🔐 Security Features

- User authentication required for all inventory operations
- CSRF protection on all forms
- Password hashing
- Session management
- SQL injection protection via Django ORM

## 🚀 Deployment

### Production Checklist
- [ ] Set `DEBUG = False` in settings.py
- [ ] Configure `ALLOWED_HOSTS`
- [ ] Set up PostgreSQL database
- [ ] Configure static files serving
- [ ] Set up environment variables for secrets
- [ ] Enable HTTPS
- [ ] Configure email backend for notifications

### Recommended Hosting Platforms
- Heroku
- PythonAnywhere
- AWS Elastic Beanstalk
- DigitalOcean App Platform
- Railway

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 👨‍💻 Author

**Yoni**
- GitHub: [@byte-of-yoni](https://github.com/byte-of-yoni)

## 🙏 Acknowledgments

- Django Documentation
- Bootstrap Team
- Chart.js Community
- ReportLab Documentation

## 📮 Support

If you have any questions or run into issues, please open an issue on GitHub.

## 🔮 Future Enhancements

- [ ] Multi-user/Multi-tenant support
- [ ] Email notifications for low stock
- [ ] Barcode/QR code scanning
- [ ] Transaction history tracking
- [ ] Advanced reporting and analytics
- [ ] Mobile app (React Native/Flutter)
- [ ] API endpoints (REST/GraphQL)
- [ ] Real-time inventory updates (WebSockets)
- [ ] Supplier management
- [ ] Purchase order system

## 📊 Project Statistics

- **Models**: 2 (InvenotryItem, Category)
- **Views**: 10+
- **Templates**: 9
- **Dependencies**: 4 main libraries
- **Features**: 15+ major features

---

**⭐ If you find this project helpful, please consider giving it a star!**
