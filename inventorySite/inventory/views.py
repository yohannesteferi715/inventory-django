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
# Create your views here.
@method_decorator(never_cache, name='dispatch')
class Index(TemplateView):
    template_name='inventory/index.html'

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
