import os
import django
import urllib.request
import urllib.parse
import json
import time

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'vehicle_rental_system.settings')
django.setup()

from vehicles.models import Vehicle

def geocode_existing_vehicles():
    """
    Geocode existing vehicles using OpenStreetMap (Nominatim) - Truly Free.
    """
    vehicles = Vehicle.objects.filter(latitude__isnull=True)
    print(f"Found {vehicles.count()} vehicles without coordinates.")

    for vehicle in vehicles:
        if vehicle.location == "Not Specified":
            continue
            
        print(f"Geocoding: {vehicle.location} for {vehicle.vehicle_name}...")
        try:
            # Nominatim requires a User-Agent to avoid blocking
            url = f"https://nominatim.openstreetmap.org/search?q={urllib.parse.quote(vehicle.location)}&format=json&limit=1"
            req = urllib.request.Request(url)
            req.add_header('User-Agent', 'DriveEase-Rental-App')
            
            with urllib.request.urlopen(req) as response:
                data = json.loads(response.read().decode())
                if data:
                    vehicle.latitude = float(data[0]['lat'])
                    vehicle.longitude = float(data[0]['lon'])
                    vehicle.save()
                    print(f"SUCCESS: {vehicle.latitude}, {vehicle.longitude}")
                else:
                    print(f"FAILED: No results found for this address.")
            
            # Respect Nominatim rate limit (1 req/sec)
            time.sleep(1)
        except Exception as e:
            print(f"ERROR: {str(e)}")

if __name__ == "__main__":
    geocode_existing_vehicles()
