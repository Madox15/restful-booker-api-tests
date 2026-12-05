import requests

ping_response = requests.get("https://restful-booker.herokuapp.com/ping")
print(f"Ping response status code: {ping_response.status_code}")

booking_response = requests.get("https://restful-booker.herokuapp.com/booking")
print(f"Booking endpoint status code: {booking_response.status_code}")

bookings = booking_response.json()

print(f"Length of booking response json: {len(bookings)}")


new_booking = {
    "firstname": "Johnathan",
    "lastname": "Smith",
    "totalprice": 999,
    "depositpaid": False,
    "bookingdates": {"checkin": "2027-01-11", "checkout": "2027-01-14"},
    "additionalneeds": "parking",
}
booking_post = requests.post(
    "https://restful-booker.herokuapp.com/booking", json=new_booking
)
booking_post_id = booking_post.json()["bookingid"]
booking_post_check = requests.get(
    f"https://restful-booker.herokuapp.com/booking/{booking_post_id}"
)
print(
    f"New booking response code: {booking_post.status_code}\nNew booking ID: {booking_post_id}"
)
if new_booking == booking_post_check.json():
    print("Booking has been posted successfully")
else:
    print("Something went wrong")
