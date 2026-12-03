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

