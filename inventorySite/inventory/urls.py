from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
urlpatterns=[
    path("",views.Index.as_view(), name='index'),
    path('dashboard/',views.Dashboard.as_view(),name='dashboard'),
    path('signup/',views.SignUpView.as_view() ,name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='inventory/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('edit-item/<int:pk>', views.EditItem.as_view(), name='edit'),
    path('additem',views.AddItem.as_view(),name='additem'),
    path('delete-item/<int:pk>',views.DeleteItem.as_view(),name='delete'),
    path('export-csv/', views.ExportCSV.as_view(), name='export_csv'),
    path('export-excel/', views.ExportExcel.as_view(), name='export_excel'),
    path('export-pdf/', views.ExportPDF.as_view(), name='export_pdf'),
    path('import-csv/', views.ImportCSV.as_view(), name='import_csv'),
] 
