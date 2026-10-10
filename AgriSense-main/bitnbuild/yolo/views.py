from django.shortcuts import render, HttpResponse
try:
    from ultralytics import YOLO
    import cv2
except ImportError:
    YOLO = None
    cv2 = None

from inventory.models import Product
from django.shortcuts import get_object_or_404, render


def out_of_stock(request):
    if request.method == 'GET':
        banana_product = Product.objects.filter(name="Banana").first()
        if banana_product and banana_product.quantity_remaining > 0:
            banana_product.quantity_remaining -= 1
            banana_product.save()
            message = "Banana quantity decreased successfully."
        else:
            message = "No bananas left in stock or banana product not found."
        print(message)

        if YOLO is not None and cv2 is not None:
            try:
                # Initialize YOLO model
                model = YOLO('yolov8n.pt')
                # Open video capture device
                cap = cv2.VideoCapture(0)

                while cap.isOpened():
                    ret, frame = cap.read()
                    if not ret:
                        break
                    results = model(frame, show=True)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
                cap.release()
                cv2.destroyAllWindows()
            except Exception as e:
                print("OpenCV/YOLO error:", e)

        return render(request, 'out_of_stock.html', {'message': message})

    else:
        return render(request, 'out_of_stock.html')



try:
    from twilio.rest import Client
except ImportError:
    Client = None




def send_report_via_sms(qty):
    print(hi)