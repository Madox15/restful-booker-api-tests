import requests

ping_response = requests.get("https://restful-booker.herokuapp.com/ping")
print(f"Ping response status code: {ping_response.status_code}")
booking_response = requests.get("https://restful-booker.herokuapp.com/booking")
bookings = booking_response.json()
first_booking_id = bookings[0]["bookingid"]
booking_response_at_index = requests.get(
    f"https://restful-booker.herokuapp.com/booking/{first_booking_id}"
)

print(f"Booking endpoint status code: {booking_response.status_code}")
print(f"First index of booking response: {bookings[0]['bookingid']}")
print(f"Length of booking response json: {len(bookings)}")
print(
    f"Status code of booking response at the first index: {booking_response_at_index.status_code}"
)
print(f"Json at the first booking index: {booking_response_at_index.json()}")
