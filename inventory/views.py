from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, F
from .models import Material, StockEntry, Supplier
from decimal import Decimal
from django.http import HttpResponse
import openpyxl
from openpyxl.styles import Font
from datetime import date


# =================== LOGIN / LOGOUT ===================

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password!')
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


# =================== DASHBOARD ===================

@login_required(login_url='login')
def dashboard(request):
    total_materials = Material.objects.count()
    from django.db.models import F
    low_stock = Material.objects.filter(quantity__lte=F('minimum_stock')).count()
    total_suppliers = Supplier.objects.count()
    recent_entries = StockEntry.objects.select_related('material', 'created_by').order_by('-date')[:10]
    
    context = {
        'total_materials': total_materials,
        'low_stock': low_stock,
        'total_suppliers': total_suppliers,
        'recent_entries': recent_entries,
    }
    return render(request, 'dashboard.html', context)


# =================== MATERIALS ===================

@login_required(login_url='login')
def material_list(request):
    materials = Material.objects.all().order_by('name')
    query = request.GET.get('q')
    category = request.GET.get('category')
    if query:
        materials = materials.filter(name__icontains=query)
    if category:
        materials = materials.filter(category=category)
    context = {
        'materials': materials,
        'categories': Material.CATEGORY_CHOICES,
    }
    return render(request, 'material_list.html', context)


@login_required(login_url='login')
def material_detail(request, pk):
    material = get_object_or_404(Material, pk=pk)
    stock_history = StockEntry.objects.filter(material=material).order_by('-date')[:20]
    context = {
        'material': material,
        'stock_history': stock_history,
    }
    return render(request, 'material_detail.html', context)


@login_required(login_url='login')
def material_add(request):
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to add materials!')
        return redirect('material_list')
    if request.method == 'POST':
        Material.objects.create(
            name=request.POST['name'],
            category=request.POST['category'],
            description=request.POST.get('description', ''),
            quantity=request.POST['quantity'],
            unit=request.POST['unit'],
            minimum_stock=request.POST['minimum_stock'],
            cost_per_unit=request.POST['cost_per_unit'],
            location=request.POST.get('location', ''),
            photo=request.FILES.get('photo'),
        )
        messages.success(request, 'Material added successfully!')
        return redirect('material_list')
    context = {'categories': Material.CATEGORY_CHOICES}
    return render(request, 'material_form.html', context)


@login_required(login_url='login')
def material_edit(request, pk):
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission to edit materials!')
        return redirect('material_list')
    material = get_object_or_404(Material, pk=pk)
    if request.method == 'POST':
        material.name = request.POST['name']
        material.category = request.POST['category']
        material.description = request.POST.get('description', '')
        material.quantity = request.POST['quantity']
        material.unit = request.POST['unit']
        material.minimum_stock = request.POST['minimum_stock']
        material.cost_per_unit = request.POST['cost_per_unit']
        material.location = request.POST.get('location', '')
        if request.FILES.get('photo'):
            material.photo = request.FILES.get('photo')
        material.save()
        messages.success(request, 'Material updated successfully!')
        return redirect('material_list')
    context = {
        'material': material,
        'categories': Material.CATEGORY_CHOICES,
    }
    return render(request, 'material_form.html', context)


# =================== STOCK IN/OUT ===================

@login_required(login_url='login')
def stock_entry(request):
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission!')
        return redirect('dashboard')
    materials = Material.objects.all()
    recent_entries = StockEntry.objects.select_related('material', 'created_by').order_by('-date')[:10]
    if request.method == 'POST':
        material = get_object_or_404(Material, pk=request.POST['material'])
        entry_type = request.POST['entry_type']
        quantity = float(request.POST['quantity'])
        if entry_type == 'out':
            if material.quantity < quantity:
                messages.error(request, 'Insufficient stock! Not enough quantity available.')
                return redirect('stock_entry')
            material.quantity -= quantity
        else:
            material.quantity += quantity
        supplier_id = request.POST.get('supplier')
        supplier = Supplier.objects.filter(pk=supplier_id).first() if supplier_id else None
        StockEntry.objects.create(
            material=material,
            entry_type=entry_type,
            quantity=quantity,
            notes=request.POST.get('notes', ''),
            created_by=request.user,
            supplier=supplier,
        )
        material.save()
        messages.success(request, f'Stock {entry_type.upper()} recorded successfully!')
        return redirect('stock_entry')
    context = {
        'materials': materials,
        'recent_entries': recent_entries,
        'suppliers': Supplier.objects.all(),
        }
    return render(request, 'stock_entry.html', context)


# =================== SUPPLIERS ===================

@login_required(login_url='login')
def supplier_list(request):
    if not request.user.is_staff:
        messages.error(request, 'You do not have permission!')
        return redirect('dashboard')
    suppliers = Supplier.objects.all()
    if request.method == 'POST':
        Supplier.objects.create(
            name=request.POST['name'],
            phone=request.POST['phone'],
            email=request.POST.get('email', ''),
            address=request.POST.get('address', ''),
        )
        messages.success(request, 'Supplier added successfully!')
        return redirect('supplier_list')
    return render(request, 'supplier_list.html', {'suppliers': suppliers})


# =================== REPORTS ===================

@login_required(login_url='login')
def reports(request):
    today = date.today()

    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    entries = StockEntry.objects.select_related(
        'material',
        'supplier',
        'created_by'
    )

    if start_date and end_date:
        entries = entries.filter(date__date__range=[start_date, end_date])
    else:
        entries = entries.filter(
            date__year=today.year,
            date__month=today.month
        )

    stock_in = entries.filter(entry_type='in').aggregate(
        total=Sum('quantity')
    )['total'] or 0

    stock_out = entries.filter(entry_type='out').aggregate(
        total=Sum('quantity')
    )['total'] or 0

    context = {
        'stock_in': stock_in,
        'stock_out': stock_out,
        'recent_entries': entries.order_by('-date'),
        'start_date': start_date,
        'end_date': end_date,
    }

    return render(request, 'reports.html', context)

def export_stock_report(request):
    workbook = openpyxl.Workbook()
    worksheet = workbook.active
    worksheet.title = "Stock Report"

    headers = [
        "Date",
        "Material",
        "Supplier",
        "Type",
        "Quantity",
        "Created By",
        "Notes"
    ]

    for col_num, header in enumerate(headers, 1):
        cell = worksheet.cell(row=1, column=col_num)
        cell.value = header
        cell.font = Font(bold=True)

    entries = StockEntry.objects.select_related(
        'material',
        'supplier',
        'created_by'
    ).order_by('-date')

    row_num = 2

    for entry in entries:
        worksheet.cell(row=row_num, column=1).value = str(entry.date)
        worksheet.cell(row=row_num, column=2).value = entry.material.name
        worksheet.cell(row=row_num, column=3).value = entry.supplier.name if entry.supplier else "-"
        worksheet.cell(row=row_num, column=4).value = entry.entry_type
        worksheet.cell(row=row_num, column=5).value = entry.quantity
        worksheet.cell(row=row_num, column=6).value = entry.created_by.username
        worksheet.cell(row=row_num, column=7).value = entry.notes

        row_num += 1

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )

    response['Content-Disposition'] = 'attachment; filename=Stock_Report.xlsx'

    workbook.save(response)

    return response