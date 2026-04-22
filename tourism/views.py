from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, FloatField, Value
from django.db.models.functions import Coalesce
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import BookingForm, EnquiryForm, UserRegistrationForm
from .models import Booking, CustomerFeedback, TourPackage

def home(request):
    return render(request, 'tourism/home.html')

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            # Create a new user without saving yet
            new_user = form.save(commit=False)
            new_user.set_password(form.cleaned_data['password'])
            new_user.save()
            messages.success(request, 'Registration successful. You can now log in.')
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'tourism/register.html', {'form': form})

@login_required
def dashboard(request):
    if request.method == 'POST':
        form = EnquiryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Your enquiry has been submitted successfully!')
            return redirect('dashboard')
    else:
        form = EnquiryForm()
    return render(request, 'tourism/dashboard.html', {'form': form})

def tour_packages(request):
    packages = TourPackage.objects.annotate(
        avg_rating=Coalesce(Avg('customerfeedback__rating'), Value(4.7), output_field=FloatField())
    )
    return render(request, 'tourism/tour_packages.html', {'packages': packages})

def book_package(request, package_id):
    tour_package = get_object_or_404(TourPackage, id=package_id)

    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect(f"{reverse('login')}?next={request.path}")

        form = BookingForm(request.POST)
        if form.is_valid():
            number_of_people = form.cleaned_data['number_of_people']
            total_amount = tour_package.price * Decimal(number_of_people)

            booking = Booking.objects.create(
                user=request.user,
                tour_package=tour_package,
                travel_date=form.cleaned_data['travel_date'],
                number_of_people=number_of_people,
                contact_name=form.cleaned_data['name'],
                contact_email=form.cleaned_data['email'],
                contact_phone=form.cleaned_data['phone'],
                payment_method=form.cleaned_data['payment_method'],
                total_amount=total_amount,
                status='Confirmed',
            )
            messages.success(request, 'Booking completed and payment recorded successfully.')
            return redirect('booking_success', booking_id=booking.id)
    else:
        initial_data = {}
        if request.user.is_authenticated:
            full_name = request.user.get_full_name().strip() or request.user.first_name or request.user.username
            initial_data = {
                'name': full_name,
                'email': request.user.email,
            }
        form = BookingForm(initial=initial_data)

    return render(request, 'tourism/book_package.html', {'package': tour_package, 'form': form})

@login_required
def feedback(request, package_id):
    package = get_object_or_404(TourPackage, id=package_id)
    if request.method == "POST":
        rating = request.POST.get('rating')
        review = request.POST.get('review')
        CustomerFeedback.objects.create(
            user=request.user, 
            tour_package=package, 
            rating=rating, 
            review=review
        )
        messages.success(request, 'Thank you for your feedback!')
        return redirect('dashboard')
    return render(request, 'tourism/feedback.html', {'package': package})

@login_required
def booking_success(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    return render(request, 'tourism/booking_success.html', {'booking': booking})

@login_required
def booking_list(request):
    bookings = Booking.objects.filter(user=request.user).select_related('tour_package').order_by('-created_at')
    return render(request, 'tourism/booking_list.html', {'bookings': bookings})

