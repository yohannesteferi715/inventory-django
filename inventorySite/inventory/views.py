from django.shortcuts import render,redirect
from django.views.generic import TemplateView,View,CreateView,UpdateView,DeleteView
from .forms import UserRegisterForm
from django.contrib.auth import authenticate,login
from django.contrib import messages
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from .models import InvenotryItem,Category
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from .forms import InvenotryItemForm
import json
import csv
from django.http import HttpResponse
from datetime import datetime
# Create your views here.
@method_decorator(never_cache, name='dispatch')
class Index(View):
    def get(self, request):
        # If user is already logged in, show them the dashboard
        if request.user.is_authenticated:
            return redirect('dashboard')
        # Otherwise show the landing page
        return render(request, 'inventory/index.html')

class Dashboard(LoginRequiredMixin,View):
    def get(self,request):
        items=InvenotryItem.objects.filter(user_id=request.user.id)
        
        # Calculate analytics before filtering
        total_items = items.count()
        low_stock_items = [item for item in items if item.is_low_stock]
        low_stock_count = len(low_stock_items)
        
        # Category breakdown
        categories = Category.objects.all()
        category_data = []
        for category in categories:
            count = items.filter(category=category).count()
            if count > 0:
                category_data.append({
                    'name': category.name,
                    'count': count
                })
        
        # Total quantity across all items
        total_quantity = sum(item.quantity for item in items)
        
        # Recent items (last 5 added)
        recent_items = items.order_by('-date_created')[:5]
        
        # Search functionality
        search_query = request.GET.get('search', '')
        if search_query:
            items = items.filter(name__icontains=search_query)
        
        # Filter by category
        category_filter = request.GET.get('category', '')
        if category_filter:
            items = items.filter(category_id=category_filter)
        
        # Filter by stock status
        stock_filter = request.GET.get('stock_status', '')
        if stock_filter == 'low':
            items = [item for item in items if item.is_low_stock]
        elif stock_filter == 'in_stock':
            items = [item for item in items if not item.is_low_stock]
        
        # Sorting
        sort_by = request.GET.get('sort', 'name')
        if sort_by == 'name':
            if isinstance(items, list):
                items = sorted(items, key=lambda x: x.name.lower())
            else:
                items = items.order_by('name')
        elif sort_by == 'quantity_asc':
            if isinstance(items, list):
                items = sorted(items, key=lambda x: x.quantity)
            else:
                items = items.order_by('quantity')
        elif sort_by == 'quantity_desc':
            if isinstance(items, list):
                items = sorted(items, key=lambda x: x.quantity, reverse=True)
            else:
                items = items.order_by('-quantity')
        elif sort_by == 'date_new':
            if isinstance(items, list):
                items = sorted(items, key=lambda x: x.date_created, reverse=True)
            else:
                items = items.order_by('-date_created')
        elif sort_by == 'date_old':
            if isinstance(items, list):
                items = sorted(items, key=lambda x: x.date_created)
            else:
                items = items.order_by('date_created')
        
        return render(request,'inventory/dashboard.html',{
            'items':items,
            'categories': categories,
            'search_query': search_query,
            'selected_category': category_filter,
            'selected_sort': sort_by,
            'selected_stock_status': stock_filter,
            # Analytics data
            'total_items': total_items,
            'low_stock_count': low_stock_count,
            'total_quantity': total_quantity,
            'category_data': json.dumps(category_data),
            'recent_items': recent_items,
            'low_stock_items': low_stock_items[:5],  # Top 5 low stock items
        })
class SignUpView(View):
    def get(self,request):
        form=UserRegisterForm()
        return render(request,'inventory/signup.html',{'form':form})
    def post(self,request):
        form=UserRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            user=authenticate(
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password1']
            )
            login(request,user)
            return redirect('index')
                
        return render(request,'inventory/signup.html',{'form':form})
class AddItem(LoginRequiredMixin,CreateView):
    template_name='inventory/item_form.html'
    success_url=reverse_lazy('dashboard')
    model=InvenotryItem
    form_class=InvenotryItemForm
    def get_context_data(self, **kwargs):
        context= super().get_context_data(**kwargs)
        context['categories']=Category.objects.all()
        return context
    def form_valid(self, form):
        form.instance.user=self.request.user
        return super().form_valid(form)
class EditItem(LoginRequiredMixin,UpdateView):
    model=InvenotryItem
    form_class=InvenotryItemForm
    template_name='inventory/item_form.html'
    success_url=reverse_lazy('dashboard')

class DeleteItem(LoginRequiredMixin,DeleteView):
    model=InvenotryItem
    template_name='inventory/delete_item.html'
    success_url=reverse_lazy('dashboard')
    context_object_name='item'


class ExportCSV(LoginRequiredMixin, View):
    """Export inventory items to CSV format"""
    def get(self, request):
        # Get user's items
        items = InvenotryItem.objects.filter(user_id=request.user.id).order_by('name')
        
        # Create the HttpResponse object with CSV header
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="inventory_export.csv"'
        
        # Create CSV writer
        writer = csv.writer(response)
        
        # Write header row
        writer.writerow(['ID', 'Name', 'Quantity', 'Category', 'Low Stock Threshold', 'Status', 'Date Created'])
        
        # Write data rows
        for item in items:
            status = 'Low Stock' if item.is_low_stock else 'In Stock'
            category_name = item.category.name if item.category else 'Uncategorized'
            writer.writerow([
                item.id,
                item.name,
                item.quantity,
                category_name,
                item.low_stock_threshold,
                status,
                item.date_created.strftime('%Y-%m-%d %H:%M:%S')
            ])
        
        return response

class ExportExcel(LoginRequiredMixin, View):
    """Export inventory items to Excel format using openpyxl"""
    def get(self, request):
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
            from openpyxl.utils import get_column_letter
        except ImportError:
            messages.error(request, 'Excel export requires openpyxl. Install it with: pip install openpyxl')
            return redirect('dashboard')
        
        # Get user's items
        items = InvenotryItem.objects.filter(user_id=request.user.id).order_by('name')
        
        # Create workbook and worksheet
        wb = Workbook()
        ws = wb.active
        ws.title = "Inventory"
        
        # Define header style
        header_fill = PatternFill(start_color='4F81BD', end_color='4F81BD', fill_type='solid')
        header_font = Font(bold=True, color='FFFFFF', size=12)
        
        # Write headers
        headers = ['ID', 'Name', 'Quantity', 'Category', 'Low Stock Threshold', 'Status', 'Date Created']
        for col_num, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # Write data rows
        for row_num, item in enumerate(items, 2):
            status = 'Low Stock' if item.is_low_stock else 'In Stock'
            category_name = item.category.name if item.category else 'Uncategorized'
            
            ws.cell(row=row_num, column=1, value=item.id)
            ws.cell(row=row_num, column=2, value=item.name)
            ws.cell(row=row_num, column=3, value=item.quantity)
            ws.cell(row=row_num, column=4, value=category_name)
            ws.cell(row=row_num, column=5, value=item.low_stock_threshold)
            ws.cell(row=row_num, column=6, value=status)
            ws.cell(row=row_num, column=7, value=item.date_created.strftime('%Y-%m-%d %H:%M:%S'))
            
            # Color code the status
            status_cell = ws.cell(row=row_num, column=6)
            if item.is_low_stock:
                status_cell.fill = PatternFill(start_color='FFC7CE', end_color='FFC7CE', fill_type='solid')
                status_cell.font = Font(color='9C0006', bold=True)
            else:
                status_cell.fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
                status_cell.font = Font(color='006100', bold=True)
        
        # Adjust column widths
        for col_num in range(1, len(headers) + 1):
            ws.column_dimensions[get_column_letter(col_num)].width = 20
        
        # Create the HttpResponse object with Excel header
        response = HttpResponse(
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="inventory_export.xlsx"'
        
        # Save workbook to response
        wb.save(response)
        
        return response

class ImportCSV(LoginRequiredMixin, View):
    """Import inventory items from CSV file"""
    
    def get(self, request):
        return render(request, 'inventory/import_csv.html')
    
    def post(self, request):
        if 'csv_file' not in request.FILES:
            messages.error(request, 'No file uploaded.')
            return render(request, 'inventory/import_csv.html')
        
        csv_file = request.FILES['csv_file']
        
        # Validate file extension
        if not csv_file.name.endswith('.csv'):
            messages.error(request, 'File must be a CSV format.')
            return render(request, 'inventory/import_csv.html')
        
        # Decode the file
        try:
            decoded_file = csv_file.read().decode('utf-8').splitlines()
        except Exception as e:
            messages.error(request, f'Error reading file: {str(e)}')
            return render(request, 'inventory/import_csv.html')
        
        # Parse CSV
        reader = csv.DictReader(decoded_file)
        
        # Track results
        success_count = 0
        error_count = 0
        errors = []
        
        # Validate headers
        expected_headers = ['name', 'quantity', 'category', 'low_stock_threshold']
        if not all(header in reader.fieldnames for header in expected_headers):
            messages.error(request, f'CSV must have headers: {", ".join(expected_headers)}')
            return render(request, 'inventory/import_csv.html')
        
        # Process each row
        for row_num, row in enumerate(reader, start=2):  # start=2 because row 1 is header
            try:
                # Validate required fields
                if not row.get('name') or not row.get('name').strip():
                    errors.append(f'Row {row_num}: Name is required')
                    error_count += 1
                    continue
                
                # Validate quantity
                try:
                    quantity = int(row.get('quantity', 0))
                    if quantity < 0:
                        raise ValueError('Quantity cannot be negative')
                except ValueError:
                    errors.append(f'Row {row_num}: Invalid quantity value')
                    error_count += 1
                    continue
                
                # Validate low stock threshold
                try:
                    threshold = int(row.get('low_stock_threshold', 10))
                    if threshold < 0:
                        raise ValueError('Threshold cannot be negative')
                except ValueError:
                    errors.append(f'Row {row_num}: Invalid low_stock_threshold value')
                    error_count += 1
                    continue
                
                # Get or create category
                category = None
                category_name = row.get('category', '').strip()
                if category_name:
                    category, created = Category.objects.get_or_create(name=category_name)
                
                # Create the item
                InvenotryItem.objects.create(
                    name=row['name'].strip(),
                    quantity=quantity,
                    category=category,
                    low_stock_threshold=threshold,
                    user=request.user
                )
                success_count += 1
                
            except Exception as e:
                errors.append(f'Row {row_num}: {str(e)}')
                error_count += 1
        
        # Display results
        if success_count > 0:
            messages.success(request, f'Successfully imported {success_count} item(s).')
        
        if error_count > 0:
            error_message = f'{error_count} row(s) failed to import.'
            if errors:
                error_message += ' Errors: ' + '; '.join(errors[:5])  # Show first 5 errors
                if len(errors) > 5:
                    error_message += f' ... and {len(errors) - 5} more'
            messages.warning(request, error_message)
        
        if success_count == 0 and error_count == 0:
            messages.info(request, 'No items to import.')
        
        return redirect('dashboard')

class ExportPDF(LoginRequiredMixin, View):
    """Export inventory report to PDF format"""
    def get(self, request):
        try:
            from reportlab.lib.pagesizes import letter, A4
            from reportlab.lib import colors
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
            from reportlab.lib.enums import TA_CENTER, TA_LEFT
        except ImportError:
            messages.error(request, 'PDF export requires reportlab. Install it with: pip install reportlab')
            return redirect('dashboard')
        
        # Get user's items
        items = InvenotryItem.objects.filter(user_id=request.user.id).order_by('name')
        
        # Calculate statistics
        total_items = items.count()
        total_quantity = sum(item.quantity for item in items)
        low_stock_items = [item for item in items if item.is_low_stock]
        low_stock_count = len(low_stock_items)
        
        # Create the HttpResponse object with PDF header
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="inventory_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
        
        # Create the PDF object
        doc = SimpleDocTemplate(response, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
        
        # Container for the 'Flowable' objects
        elements = []
        
        # Define styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#4F81BD'),
            spaceAfter=30,
            alignment=TA_CENTER
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#4F81BD'),
            spaceAfter=12,
            spaceBefore=12
        )
        
        # Add title
        title = Paragraph("Inventory Management Report", title_style)
        elements.append(title)
        
        # Add generation date
        date_text = Paragraph(f"<para align=center>Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</para>", styles['Normal'])
        elements.append(date_text)
        elements.append(Spacer(1, 0.3*inch))
        
        # Add summary statistics
        summary_heading = Paragraph("Summary Statistics", heading_style)
        elements.append(summary_heading)
        
        summary_data = [
            ['Total Items', str(total_items)],
            ['Total Quantity', str(total_quantity)],
            ['Low Stock Items', str(low_stock_count)],
            ['Categories', str(Category.objects.count())]
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#E8F4F8')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING', (0, 0), (-1, -1), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        elements.append(summary_table)
        elements.append(Spacer(1, 0.3*inch))
        
        # Add low stock alerts if any
        if low_stock_items:
            alert_heading = Paragraph("⚠ Low Stock Alerts", heading_style)
            elements.append(alert_heading)
            
            alert_data = [['Item Name', 'Current Qty', 'Threshold', 'Category']]
            for item in low_stock_items[:10]:  # Show top 10
                category_name = item.category.name if item.category else 'N/A'
                alert_data.append([
                    item.name,
                    str(item.quantity),
                    str(item.low_stock_threshold),
                    category_name
                ])
            
            alert_table = Table(alert_data, colWidths=[2.5*inch, 1.2*inch, 1.2*inch, 1.6*inch])
            alert_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FF6B6B')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
                ('TOPPADDING', (0, 0), (-1, -1), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FFF5F5')])
            ]))
            elements.append(alert_table)
            elements.append(Spacer(1, 0.3*inch))
        
        # Add all items table
        items_heading = Paragraph("Complete Inventory List", heading_style)
        elements.append(items_heading)
        
        # Create items table data
        items_data = [['ID', 'Name', 'Quantity', 'Category', 'Threshold', 'Status']]
        for item in items:
            status = 'Low Stock' if item.is_low_stock else 'In Stock'
            category_name = item.category.name if item.category else 'N/A'
            items_data.append([
                str(item.id),
                item.name[:30],  # Truncate long names
                str(item.quantity),
                category_name[:20],
                str(item.low_stock_threshold),
                status
            ])
        
        items_table = Table(items_data, colWidths=[0.5*inch, 2*inch, 0.9*inch, 1.3*inch, 0.9*inch, 1*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4F81BD')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F0F0F0')])
        ]))
        elements.append(items_table)
        
        # Add footer
        elements.append(Spacer(1, 0.3*inch))
        footer_text = Paragraph(
            f"<para align=center><i>End of Report - Total {total_items} items listed</i></para>",
            styles['Normal']
        )
        elements.append(footer_text)
        
        # Build PDF
        doc.build(elements)
        
        return response
