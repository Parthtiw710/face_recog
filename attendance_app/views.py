from django.shortcuts import render
from django.http import JsonResponse
from .models import Person, Attendance
from attendance_app.utils import detect_faces, crop_face, get_embedding, train_model_function, recognize_faces2
import os
from django.conf import settings
from django.core.files.base import ContentFile
import base64
from io import BytesIO
from PIL import Image
import datetime



from django.views.decorators.csrf import csrf_exempt

def home(request):
    return render(request, 'base.html')

def capture_images(request):
    if request.method == 'POST':
        print(':Yes Data is captured :')
        name = request.POST.get('name')
        images = request.POST.getlist('images')
        os.makedirs(os.path.join(settings.MEDIA_ROOT, 'images', name), exist_ok=True)
        for i, img_data in enumerate(images):
            img_data = img_data.split(',')[1]
            img = Image.open(BytesIO(base64.b64decode(img_data)))
            img_path = os.path.join(settings.MEDIA_ROOT, 'images', name, f'image_{i}.jpg')
            img.save(img_path)
        person, created = Person.objects.get_or_create(name=name)
        train_model_function()
        return JsonResponse({'status': 'success'})
    return render(request, 'capture.html')

# def train_model(request):
#     train_model_function()
#     return JsonResponse({'status': 'Model trained successfully'})

#@csrf_exempt
def recognize_faces(request):
    print(':recognize face:',request)
    if request.method == 'POST':
        img_data = request.POST.get('image')
        img_data = img_data.split(',')[1]
        img = Image.open(BytesIO(base64.b64decode(img_data)))
        img_path = os.path.join(settings.MEDIA_ROOT, 'temp.jpg')
        img.save(img_path)
        print('My temp is saved')
        name = recognize_faces2(img_path)
        if name != 'Unknown':
            person = Person.objects.get(name=name)
            Attendance.objects.create(person=person)
            return JsonResponse({'status': 'success', 'name': name})
        return JsonResponse({'status': 'error', 'message': 'Unknown face'})
    return render(request, 'recognize.html')

def view_logs(request):
    logs = Attendance.objects.all().order_by('-date', '-time')
    return render(request, 'logs.html', {'logs': logs})