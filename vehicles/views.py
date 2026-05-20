from urllib import request

from django.shortcuts import render
from .models import Vehicle

def vehicle_list(request):

    vehicles = Vehicle.objects.all()

    return render(request,'vehicle_list.html',{
        'vehicles':vehicles
    })

from django.shortcuts import render
from .models import Vehicle

from bookings.views import haversine, get_coordinates

def home(request):
    from django.db.models import Q
    
    q = request.GET.get('q', '')
    loc = request.GET.get('loc', '')
    lat = request.GET.get('lat')
    lng = request.GET.get('lng')
    v_type = request.GET.get('type')

    search_performed = bool(loc)
    vehicles = []

    # Get base available vehicles (include 'approved' as well)
    available_vehicles = Vehicle.objects.filter(Q(status='available') | Q(status='approved'))
    if q:
        available_vehicles = available_vehicles.filter(Q(vehicle_name__icontains=q) | Q(brand__icontains=q))
    
    if v_type and v_type != 'all':
        available_vehicles = available_vehicles.filter(vehicle_type=v_type)

    if search_performed:
        # --- SEARCH LOGIC (Distance Sorting) ---
        center_lat, center_lng = None, None
        if lat and lng:
            try:
                center_lat, center_lng = float(lat), float(lng)
            except:
                pass
        
        if not center_lat or not center_lng:
            center_lat, center_lng = get_coordinates(loc)

        if center_lat and center_lng:
            nearby_vehicles = []
            other_vehicles = []
            for v in available_vehicles:
                if v.latitude and v.longitude:
                    dist = haversine(center_lat, center_lng, v.latitude, v.longitude)
                    v.dist_km = round(dist, 1)
                    if dist <= 10:
                        v.is_nearby = True
                        nearby_vehicles.append(v)
                    else:
                        v.is_nearby = False
                        other_vehicles.append(v)
                else:
                    # Vehicles without coordinates go to "Further Away" list by default
                    v.is_nearby = False
                    v.dist_km = None
                    other_vehicles.append(v)
            
            # Sort vehicles with distance first
            nearby_vehicles.sort(key=lambda x: x.dist_km)
            other_vehicles.sort(key=lambda x: (x.dist_km is None, x.dist_km))
            vehicles = nearby_vehicles + other_vehicles
            
            context = {
                'vehicles': vehicles,
                'nearby_vehicles': nearby_vehicles,
                'other_vehicles': other_vehicles,
                'q': q,
                'loc': loc,
                'search_performed': search_performed,
                'current_type': v_type
            }
        else:
            # Fallback: Coordinates failed, try a fuzzy match or just show all with warning
            # Split loc to try a broader match
            search_query = loc.split(',')[0]
            vehicles = available_vehicles.filter(Q(location__icontains=search_query) | Q(location__icontains=loc))
            if not vehicles.exists():
                vehicles = available_vehicles.order_by('-id')

            context = {
                'vehicles': vehicles,
                'q': q,
                'loc': loc,
                'search_performed': search_performed,
                'current_type': v_type,
                'geo_failed': True
            }
    else:
        vehicles = available_vehicles.order_by('-id')
        context = {
            'vehicles': vehicles,
            'q': q,
            'loc': loc,
            'search_performed': search_performed,
            'current_type': v_type
        }

    return render(request, 'home.html', context)





from django.shortcuts import render, redirect
from .models import Vehicle
from users.models import User



def add_vehicle(request):

    if request.method == "POST":

        vehicle_name = request.POST['vehicle_name']
        brand = request.POST['brand']
        vehicle_type = request.POST.get('vehicle_type', 'car')
        engine_cc = request.POST['engine_cc']
        year_purchased = request.POST['year_purchased']
        price_per_day = request.POST['price_per_day']
        location = request.POST.get('location', 'Not Specified')
        max_delivery_range = request.POST.get('max_delivery_range', 50)
        
        lat = request.POST.get('lat')
        lng = request.POST.get('lng')

        image = request.FILES.get('image')
        document = request.FILES.get('document')

        owner_id = request.session['user_id']
        owner = User.objects.get(id=owner_id)

        Vehicle.objects.create(
            vehicle_name=vehicle_name,
            brand=brand,
            vehicle_type=vehicle_type,
            engine_cc=engine_cc,
            year_purchased=year_purchased,
            price_per_day=price_per_day,
            location=location,
            latitude=float(lat) if lat else None,
            longitude=float(lng) if lng else None,
            max_delivery_range=max_delivery_range,
            image=image,
            document=document,
            owner=owner,
            status="pending"
        )

        return redirect('owner_dashboard')

    return render(request, 'add_vehicle.html')



def my_vehicles(request):

    owner_id = request.session['user_id']

    vehicles = Vehicle.objects.filter(owner_id=owner_id)

    return render(request,"my_vehicles.html",{"vehicles":vehicles})

from .models import Review, VehicleImage
from django.db.models import Avg

def vehicle_details(request, id):
    vehicle = Vehicle.objects.get(id=id)
    reviews = Review.objects.filter(vehicle=vehicle)
    images = VehicleImage.objects.filter(vehicle=vehicle)
    
    # Calculate average rating
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
    if avg_rating:
        avg_rating = round(avg_rating, 1)
    
    context = {
        'vehicle': vehicle,
        'reviews': reviews,
        'images': images,
        'avg_rating': avg_rating,
        'stars': range(1, 6)
    }
    
    return render(request, 'vehicle_details.html', context)

def approve_vehicle(request, id):
    vehicle = Vehicle.objects.get(id=id)
    vehicle.status = 'available'
    vehicle.save()
    return redirect('admin_dashboard')

def reject_vehicle(request, id):
    vehicle = Vehicle.objects.get(id=id)
    vehicle.status = 'rejected'
    vehicle.save()
    return redirect('admin_dashboard')
