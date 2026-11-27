from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib import messages
from services.models import Service
from projects.models import Project
from projects.forms import ProjectForm
from inquiries.models import Customer, Inquiry, Quotation
from services.forms import ServiceForm
from django.db.models import Q
from django.core.paginator import Paginator
from inquiries.forms import QuotationForm
from django.contrib.auth import get_user_model
from django.db import transaction
from django.contrib.auth.decorators import permission_required

from django.http import HttpResponse
from django.utils.dateparse import parse_date

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
import csv

from datetime import timedelta

from django.db.models import Count, Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone

from accounts.models import StaffProfile
from accounts.forms import (
    StaffCreateForm,
    StaffEditForm,
    StaffProfileForm,
)

from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


User = get_user_model()


def safe_csv_value(value):
    """
    Prevent spreadsheet formula injection in CSV exports.
    """
    if value is None:
        return ''

    value = str(value)

    # Check for dangerous formula prefixes.
    if value.lstrip().startswith(('=', '+', '-', '@')):
        return "'" + value

    return value




@login_required
def dashboard_home(request):
    if not request.user.is_staff:
        raise PermissionDenied

    today = timezone.localdate()

    # Calculate the beginning of the six-month reporting period
    month_index = today.year * 12 + today.month - 1 - 5
    start_year, start_month = divmod(month_index, 12)
    start_month += 1

    start_date = today.replace(
        year=start_year,
        month=start_month,
        day=1
    )

    # General statistics
    total_services = Service.objects.count()
    active_services = Service.objects.filter(is_active=True).count()
    total_projects = Project.objects.count()
    total_customers = Customer.objects.count()

    total_inquiries = Inquiry.objects.count()
    new_inquiries = Inquiry.objects.filter(status='new').count()

    total_quotations = Quotation.objects.count()
    accepted_quotations = Quotation.objects.filter(
        status='accepted'
    ).count()

    accepted_quotation_value = (
        Quotation.objects.filter(status='accepted')
        .aggregate(total=Sum('amount'))['total'] or 0
    )

    # Monthly enquiry statistics
    monthly_data = (
        Inquiry.objects
        .filter(created_at__date__gte=start_date)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('month')
    )

    monthly_lookup = {
        item['month'].strftime('%Y-%m'): item['total']
        for item in monthly_data
    }

    monthly_labels = []
    monthly_inquiries = []

    for offset in range(6):
        month_index = start_year * 12 + start_month - 1 + offset
        year, month = divmod(month_index, 12)
        month += 1

        month_date = today.replace(
            year=year,
            month=month,
            day=1
        )

        key = month_date.strftime('%Y-%m')

        monthly_labels.append(month_date.strftime('%b %Y'))
        monthly_inquiries.append(monthly_lookup.get(key, 0))

    # Enquiry status breakdown
    inquiry_status_data = (
        Inquiry.objects
        .values('status')
        .annotate(total=Count('id'))
    )

    inquiry_status_labels = [
        item['status'].title()
        for item in inquiry_status_data
    ]

    inquiry_status_counts = [
        item['total']
        for item in inquiry_status_data
    ]

    context = {
        'total_services': total_services,
        'active_services': active_services,
        'total_projects': total_projects,
        'total_customers': total_customers,
        'total_inquiries': total_inquiries,
        'new_inquiries': new_inquiries,
        'total_quotations': total_quotations,
        'accepted_quotations': accepted_quotations,
        'accepted_quotation_value': accepted_quotation_value,
        'recent_inquiries': Inquiry.objects.select_related(
            'customer', 'service'
        ).order_by('-created_at')[:5],

        'monthly_labels': monthly_labels,
        'monthly_inquiries': monthly_inquiries,
        'inquiry_status_labels': inquiry_status_labels,
        'inquiry_status_counts': inquiry_status_counts,
    }

    return render(
        request,
        'dashboard/dashboard_home.html',
        context
    )




@login_required
@permission_required('services.view_service', raise_exception=True)
def service_management(request):
    services = Service.objects.all()

    return render(
        request,
        'dashboard/services/service_list.html',
        {'services': services}
    )


@login_required
@permission_required('services.add_service', raise_exception=True)
def service_create(request):
    form = ServiceForm(request.POST or None, request.FILES or None)

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, 'Service created successfully!')
            return redirect('dashboard_service_list')

    return render(
        request,
        'dashboard/services/service_form.html',
        {'form': form, 'page_title': 'Add New Service'}
    )


@login_required
@permission_required('services.change_service', raise_exception=True)
def service_update(request, pk):
    service = get_object_or_404(Service, pk=pk)

    form = ServiceForm(
        request.POST or None,
        request.FILES or None,
        instance=service
    )

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, 'Service updated successfully!')
            return redirect('dashboard_service_list')

    return render(
        request,
        'dashboard/services/service_form.html',
        {'form': form, 'page_title': 'Edit Service'}
    )


@login_required
@permission_required('services.delete_service', raise_exception=True)
def service_delete(request, pk):
    service = get_object_or_404(Service, pk=pk)

    if request.method == 'POST':
        service.delete()
        messages.success(request, 'Service deleted successfully!')
        return redirect('dashboard_service_list')

    return render(
        request,
        'dashboard/services/service_confirm_delete.html',
        {'service': service}
    )


@login_required
@permission_required('projects.view_project', raise_exception=True)
def project_management(request):

    projects = Project.objects.prefetch_related(
        'services'
    ).all()

    return render(
        request,
        'dashboard/projects/project_list.html',
        {'projects': projects}
    )


@login_required
@permission_required('projects.add_project', raise_exception=True)
def project_create(request):

    form = ProjectForm(
        request.POST or None,
        request.FILES or None,
       
    )

    if request.method == 'POST':
        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Project created successfully!'
            )

            return redirect('dashboard_project_list')

    return render(
        request,
        'dashboard/projects/project_form.html',
        {
            'form': form,
            'page_title': 'Add New Project'
        }
    )

@login_required
@permission_required('projects.change_project', raise_exception=True)
def project_update(request, pk):
    if not request.user.is_staff:
        raise PermissionDenied

    project = get_object_or_404(Project, pk=pk)

    form = ProjectForm(
        request.POST or None,
        request.FILES or None,
        instance=project
    )

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated successfully!')
            return redirect('dashboard_project_list')

    return render(
        request,
        'dashboard/projects/project_form.html',
        {'form': form, 'page_title': 'Edit Project'}
    )


@login_required
@permission_required('projects.delete_project', raise_exception=True)
def project_delete(request, pk):
    if not request.user.is_staff:
        raise PermissionDenied

    project = get_object_or_404(Project, pk=pk)

    if request.method == 'POST':
        project.delete()
        messages.success(request, 'Project deleted successfully!')
        return redirect('dashboard_project_list')

    return render(
        request,
        'dashboard/projects/project_confirm_delete.html',
        {'project': project}
    )



@login_required
@permission_required('inquiries.view_inquiry', raise_exception=True)
def inquiry_management(request):
    if not request.user.is_staff:
        raise PermissionDenied

    inquiries = Inquiry.objects.select_related(
        'customer', 'service'
    ).order_by('-created_at')

    search_query = request.GET.get('q', '').strip()

    if search_query:
        inquiries = inquiries.filter(
            Q(customer__full_name__icontains=search_query) |
            Q(customer__email__icontains=search_query) |
            Q(customer__phone__icontains=search_query) |
            Q(message__icontains=search_query)
        )

    status_filter = request.GET.get('status', '')

    if status_filter in dict(Inquiry.STATUS_CHOICES):
        inquiries = inquiries.filter(status=status_filter)

    type_filter = request.GET.get('type', '')

    if type_filter in dict(Inquiry.INQUIRY_TYPE_CHOICES):
        inquiries = inquiries.filter(inquiry_type=type_filter)

    paginator = Paginator(inquiries, 10)
    page_obj = paginator.get_page(request.GET.get('page'))

    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'status_choices': Inquiry.STATUS_CHOICES,
        'type_choices': Inquiry.INQUIRY_TYPE_CHOICES,
    }

    return render(
        request,
        'dashboard/inquiries/inquiry_list.html',
        context
    )


@login_required
@permission_required('inquiries.view_inquiry', raise_exception=True)
def inquiry_detail(request, inquiry_id):
    if not request.user.is_staff:
        raise PermissionDenied

    inquiry = get_object_or_404(
        Inquiry.objects.select_related('customer', 'service'),
        pk=inquiry_id
    )

    if request.method == 'POST':

        if not request.user.has_perm('inquiries.change_inquiry'):
            raise PermissionDenied

        new_status = request.POST.get('status')
        valid_statuses = dict(Inquiry.STATUS_CHOICES)

        if new_status in valid_statuses:
            inquiry.status = new_status
            inquiry.save(update_fields=['status'])

            messages.success(
                request,
                'Enquiry status updated successfully!'
            )

            return redirect(
                'dashboard_inquiry_detail',
                inquiry_id=inquiry.pk
            )

        messages.error(request, 'Please select a valid enquiry status.')

    return render(
        request,
        'dashboard/inquiries/inquiry_detail.html',
        {
            'inquiry': inquiry,
            'status_choices': Inquiry.STATUS_CHOICES,
        }
    )


@login_required
@permission_required('inquiries.view_quotation', raise_exception=True)
def quotation_management(request):
    if not request.user.is_staff:
        raise PermissionDenied

    quotations = Quotation.objects.select_related(
        'inquiry',
        'inquiry__customer',
        'inquiry__service'
    ).order_by('-created_at')

    context = {
        'quotations': quotations,
    }

    return render(
        request,
        'dashboard/quotations/quotation_list.html',
        context
    )

@login_required
@permission_required('inquiries.add_quotation', raise_exception=True)
def quotation_create(request, inquiry_id):
    if not request.user.is_staff:
        raise PermissionDenied

    inquiry = get_object_or_404(Inquiry, pk=inquiry_id)

    form = QuotationForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            quotation = form.save(commit=False)
            quotation.inquiry = inquiry
            quotation.save()

            messages.success(
                request,
                'Quotation created successfully!'
            )

            return redirect('dashboard_quotation_list')

    return render(
        request,
        'dashboard/quotations/quotation_form.html',
        {
            'form': form,
            'page_title': 'Create Quotation',
            'inquiry': inquiry,
        }
    )


@login_required
@permission_required('inquiries.change_quotation', raise_exception=True)
def quotation_update(request, quotation_id):
    if not request.user.is_staff:
        raise PermissionDenied

    quotation = get_object_or_404(Quotation, pk=quotation_id)

    form = QuotationForm(
        request.POST or None,
        instance=quotation
    )

    if request.method == 'POST':
        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Quotation updated successfully!'
            )

            return redirect('dashboard_quotation_list')

    return render(
        request,
        'dashboard/quotations/quotation_form.html',
        {
            'form': form,
            'page_title': 'Update Quotation',
            'inquiry': quotation.inquiry,
        }
    )


@login_required
@permission_required('inquiries.delete_quotation', raise_exception=True)
def quotation_delete(request, quotation_id):
    if not request.user.is_staff:
        raise PermissionDenied

    quotation = get_object_or_404(Quotation, pk=quotation_id)

    if request.method == 'POST':
        quotation.delete()

        messages.success(
            request,
            'Quotation deleted successfully!'
        )

        return redirect('dashboard_quotation_list')

    return render(
        request,
        'dashboard/quotations/quotation_confirm_delete.html',
        {'quotation': quotation}
    )


@login_required
def staff_management(request):
    if not request.user.is_superuser:
        raise PermissionDenied

    staff_members = StaffProfile.objects.select_related(
        'user'
    ).filter(user__is_staff=True).order_by('user__username')

    return render(
        request,
        'dashboard/staff/staff_list.html',
        {'staff_members': staff_members}
    )


@login_required
def staff_create(request):
    if not request.user.is_superuser:
        raise PermissionDenied

    user_form = StaffCreateForm(request.POST or None)
    profile_form = StaffProfileForm(request.POST or None)

    if request.method == 'POST':
        if user_form.is_valid() and profile_form.is_valid():

            with transaction.atomic():
                user = user_form.save(commit=False)

                # This account is a staff member,
                # not automatically a superuser.
                user.is_staff = True
                user.is_superuser = False
                user.save()

                profile = profile_form.save(commit=False)
                profile.user = user
                profile.save()

            messages.success(
                request,
                'Staff account created successfully!'
            )

            return redirect('dashboard_staff_list')

    return render(
        request,
        'dashboard/staff/staff_form.html',
        {
            'user_form': user_form,
            'profile_form': profile_form,
            'page_title': 'Create Staff Account',
        }
    )


@login_required
def staff_update(request, pk):
    if not request.user.is_superuser:
        raise PermissionDenied

    staff_profile = get_object_or_404(
        StaffProfile.objects.select_related('user'),
        pk=pk,
        user__is_staff=True,
    )

    user_form = StaffEditForm(
        request.POST or None,
        instance=staff_profile.user
    )

    profile_form = StaffProfileForm(
        request.POST or None,
        instance=staff_profile
    )

    if request.method == 'POST':
        if user_form.is_valid() and profile_form.is_valid():

            with transaction.atomic():
                user_form.save()
                profile_form.save()

            messages.success(
                request,
                'Staff details updated successfully!'
            )

            return redirect('dashboard_staff_list')

    return render(
        request,
        'dashboard/staff/staff_form.html',
        {
            'user_form': user_form,
            'profile_form': profile_form,
            'page_title': 'Update Staff Account',
        }
    )


@login_required
@permission_required('inquiries.view_inquiry', raise_exception=True)
@permission_required('inquiries.view_quotation', raise_exception=True)
def export_excel_report(request):

    # Get the selected dates
    start_date = parse_date(request.GET.get('start_date', ''))
    end_date = parse_date(request.GET.get('end_date', ''))

    # Retrieve enquiries
    inquiries = Inquiry.objects.select_related(
        'customer', 'service'
    ).order_by('-created_at')

    # Retrieve quotations
    quotations = Quotation.objects.select_related(
        'inquiry__customer'
    ).order_by('-created_at')

    # Apply date filters
    if start_date:
        inquiries = inquiries.filter(
            created_at__date__gte=start_date
        )
        quotations = quotations.filter(
            created_at__date__gte=start_date
        )

    if end_date:
        inquiries = inquiries.filter(
            created_at__date__lte=end_date
        )
        quotations = quotations.filter(
            created_at__date__lte=end_date
        )

    # Create Excel workbook
    workbook = Workbook()

    # -------------------------
    # ENQUIRIES WORKSHEET
    # -------------------------

    enquiry_sheet = workbook.active
    enquiry_sheet.title = 'Enquiries'

    enquiry_headers = [
        'ID',
        'Customer',
        'Email',
        'Phone',
        'Service',
        'Enquiry Type',
        'Status',
        'Message',
        'Date Received',
    ]

    enquiry_sheet.append(enquiry_headers)

    for inquiry in inquiries:
        enquiry_sheet.append([
            inquiry.id,
            inquiry.customer.full_name,
            inquiry.customer.email,
            inquiry.customer.phone,
            inquiry.service.name if inquiry.service else 'Not specified',
            inquiry.get_inquiry_type_display(),
            inquiry.get_status_display(),
            inquiry.message,
            inquiry.created_at.strftime('%Y-%m-%d %H:%M'),
        ])

    # -------------------------
    # QUOTATIONS WORKSHEET
    # -------------------------

    quotation_sheet = workbook.create_sheet(
        title='Quotations'
    )

    quotation_headers = [
        'Quotation ID',
        'Customer',
        'Amount',
        'Status',
        'Valid Until',
        'Date Created',
    ]

    quotation_sheet.append(quotation_headers)

    for quotation in quotations:
        quotation_sheet.append([
            quotation.id,
            quotation.inquiry.customer.full_name,
            float(quotation.amount),
            quotation.get_status_display(),
            quotation.valid_until.strftime('%Y-%m-%d')
            if quotation.valid_until else 'Not specified',
            quotation.created_at.strftime('%Y-%m-%d %H:%M'),
        ])

    # -------------------------
    # FORMAT WORKSHEETS
    # -------------------------

    for sheet in workbook.worksheets:

        # Format headings
        for cell in sheet[1]:
            cell.font = Font(
                bold=True,
                color='FFFFFF'
            )
            cell.fill = PatternFill(
                start_color='17243A',
                end_color='17243A',
                fill_type='solid'
            )
            cell.alignment = Alignment(
                horizontal='center'
            )

        # Automatically adjust column widths
        for column in sheet.columns:
            max_length = 0
            column_letter = get_column_letter(
                column[0].column
            )

            for cell in column:
                if cell.value is not None:
                    max_length = max(
                        max_length,
                        len(str(cell.value))
                    )

            sheet.column_dimensions[
                column_letter
            ].width = min(max_length + 3, 45)

        sheet.freeze_panes = 'A2'
        sheet.auto_filter.ref = sheet.dimensions

    # -------------------------
    # SEND EXCEL FILE
    # -------------------------

    response = HttpResponse(
        content_type=(
            'application/vnd.openxmlformats-officedocument.'
            'spreadsheetml.sheet'
        )
    )

    response['Content-Disposition'] = (
        'attachment; filename="jams_jams_business_report.xlsx"'
    )

    workbook.save(response)

    return response


@login_required
@permission_required('inquiries.view_inquiry', raise_exception=True)
@permission_required('inquiries.view_quotation', raise_exception=True)
def export_pdf_report(request):

    # Get date filters
    start_date = parse_date(request.GET.get('start_date', ''))
    end_date = parse_date(request.GET.get('end_date', ''))

    # Retrieve enquiries and quotations
    inquiries = Inquiry.objects.select_related(
        'customer', 'service'
    ).order_by('-created_at')

    quotations = Quotation.objects.select_related(
        'inquiry__customer'
    ).order_by('-created_at')

    if start_date:
        inquiries = inquiries.filter(
            created_at__date__gte=start_date
        )
        quotations = quotations.filter(
            created_at__date__gte=start_date
        )

    if end_date:
        inquiries = inquiries.filter(
            created_at__date__lte=end_date
        )
        quotations = quotations.filter(
            created_at__date__lte=end_date
        )

    # Create PDF in memory
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=15 * mm,
        bottomMargin=15 * mm,
    )

    styles = getSampleStyleSheet()
    elements = []

    # Report heading
    elements.append(
        Paragraph(
            "JAMS &amp; JAMS GLOBAL SERVICES",
            styles['Title']
        )
    )

    elements.append(
        Paragraph(
            "Business Management Report",
            styles['Heading2']
        )
    )

    period = (
        f"Reporting period: {start_date or 'Beginning'} "
        f"to {end_date or 'Present'}"
    )

    elements.append(
        Paragraph(period, styles['Normal'])
    )

    elements.append(Spacer(1, 10 * mm))

    # Enquiry summary
    elements.append(
        Paragraph("Customer Enquiries", styles['Heading2'])
    )

    enquiry_data = [[
        'ID',
        'Customer',
        'Email',
        'Service',
        'Type',
        'Status',
        'Date Received',
    ]]

    for inquiry in inquiries:
        enquiry_data.append([
            str(inquiry.id),
            Paragraph(
                inquiry.customer.full_name,
                styles['BodyText']
            ),
            Paragraph(
                inquiry.customer.email,
                styles['BodyText']
            ),
            Paragraph(
                inquiry.service.name if inquiry.service else 'Not specified',
                styles['BodyText']
            ),
            inquiry.get_inquiry_type_display(),
            inquiry.get_status_display(),
            inquiry.created_at.strftime('%d %b %Y'),
        ])

    enquiry_table = Table(
        enquiry_data,
        repeatRows=1
    )

    enquiry_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#17243A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTSIZE', (0, 0), (-1, -1), 7),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor('#F2F4F7')
        ]),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
    ]))

    elements.append(enquiry_table)

    elements.append(Spacer(1, 12 * mm))

    # Quotation summary
    elements.append(
        Paragraph("Customer Quotations", styles['Heading2'])
    )

    quotation_data = [[
        'ID',
        'Customer',
        'Amount (NGN)',
        'Status',
        'Valid Until',
        'Date Created',
    ]]

    for quotation in quotations:
        quotation_data.append([
            str(quotation.id),
            Paragraph(
                quotation.inquiry.customer.full_name,
                styles['BodyText']
            ),
            f"NGN {quotation.amount:,.2f}",
            quotation.get_status_display(),
            quotation.valid_until.strftime('%d %b %Y')
            if quotation.valid_until else 'Not specified',
            quotation.created_at.strftime('%d %b %Y'),
        ])

    quotation_table = Table(
        quotation_data,
        repeatRows=1
    )

    quotation_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#17243A')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('FONTSIZE', (0, 0), (-1, -1), 7),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor('#F2F4F7')
        ]),
    ]))

    elements.append(quotation_table)

    # Generate document
    document.build(elements)

    buffer.seek(0)

    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/pdf'
    )

    response['Content-Disposition'] = (
        'attachment; filename="jams_jams_business_report.pdf"'
    )

    return response



@login_required
@permission_required('inquiries.view_inquiry', raise_exception=True)
@permission_required('inquiries.view_quotation', raise_exception=True)
def export_csv_report(request):

    start_date = parse_date(request.GET.get('start_date', ''))
    end_date = parse_date(request.GET.get('end_date', ''))

    # Validate reporting date range.
    if start_date and end_date and start_date > end_date:
        messages.error(
            request,
            'The start date cannot be later than the end date.'
        )
        return redirect('dashboard_reports')

    inquiries = Inquiry.objects.select_related(
        'customer', 'service'
    ).order_by('-created_at')

    if start_date:
        inquiries = inquiries.filter(
            created_at__date__gte=start_date
        )

    if end_date:
        inquiries = inquiries.filter(
            created_at__date__lte=end_date
        )

    response = HttpResponse(
        content_type='text/csv; charset=utf-8'
    )

    response['Content-Disposition'] = (
        'attachment; filename="jams_jams_enquiries.csv"'
    )

    # Excel-friendly UTF-8 encoding.
    response.write('\ufeff')

    writer = csv.writer(response)

    writer.writerow([
        'ID',
        'Customer',
        'Email',
        'Phone',
        'Service',
        'Enquiry Type',
        'Status',
        'Message',
        'Date Received',
    ])

    for inquiry in inquiries:

        writer.writerow([
            inquiry.id,
            safe_csv_value(inquiry.customer.full_name),
            safe_csv_value(inquiry.customer.email),
            safe_csv_value(inquiry.customer.phone),
            safe_csv_value(
                inquiry.service.name if inquiry.service else 'Not specified'
            ),
            safe_csv_value(inquiry.get_inquiry_type_display()),
            safe_csv_value(inquiry.get_status_display()),
            safe_csv_value(inquiry.message),
            inquiry.created_at.strftime('%Y-%m-%d %H:%M'),
        ])

    return response


@login_required
@permission_required('inquiries.view_inquiry', raise_exception=True)
@permission_required('inquiries.view_quotation', raise_exception=True)
def reports_page(request):

    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')

    context = {
        'start_date': start_date,
        'end_date': end_date,
    }

    return render(
        request,
        'dashboard/reports/reports_home.html',
        context
    )
