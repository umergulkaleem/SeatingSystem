from django.shortcuts import render,HttpResponse
from  .models import Student,Classes
from collections import defaultdict
from xhtml2pdf import pisa
from django.template.loader import render_to_string
import math
from django.http import HttpResponse
from django.template.loader import get_template


def index(request):
    # return HttpResponse("This is the Landing Page neweww")
    context = {
        'variable':"this is sent",
        "variable1":"this is the second variable"
    }
    return render(request,"index.html",context)



def generate_seating_pdf(request):
    selected_classes = request.GET.getlist('class')
    selected_sections = request.GET.getlist('section')

    if not selected_classes or not selected_sections:
        return HttpResponse("Please select at least one class and section.")

    # Fetch all selected students ordered by section then roll number
    all_students = Student.objects.filter(inclass__in=selected_sections).order_by('inclass', 'rollno')

    # Fetch all selected classrooms
    class_rooms = Classes.objects.filter(name__in=selected_classes)

    if not class_rooms.exists():
        return HttpResponse("No valid classrooms found.")

    total_students = len(all_students)
    if total_students == 0:
        return HttpResponse("No students found for selected sections.")

    class_data = []
    student_index = 0

    for room in class_rooms:
        capacity = room.capacity

        # Pull students only up to the class capacity
        room_students = all_students[student_index:student_index + capacity]
        student_index += len(room_students)

        # Dynamically calculate row/col grid (e.g., 6 cols max)
        cols = 5
        rows = math.ceil(len(room_students) / cols)

        seating_grid = [[None for _ in range(cols)] for _ in range(rows)]

        for idx, student in enumerate(room_students):
            r = idx // cols
            c = idx % cols
            student.row = r + 1  # for display
            student.col = c + 1
            student.room = room.name
            seating_grid[r][c] = student

        class_data.append({
            'room': room.name,
            'data': seating_grid,
        })

        # Stop if all students are assigned
        if student_index >= total_students:
            break

    if not class_data:
        return HttpResponse("No students assigned to any room.")

    # Generate PDF from template
    html = render_to_string('pdf_template.html', {'class_data': class_data})
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filarrangement.pdf"'
    pisa.CreatePDF(html, dest=response)
    return response

def student(request):
    students = Student.objects.all().order_by('inclass','rollno')
    print("Fetched students:", students)
    grouped = defaultdict(list)
    
    for student in students:
        grouped[student.inclass].append(student)
    grouped_students = dict(grouped)
    
    return render(request,"student.html",{"grouped_students":grouped_students})

def classes(request):
    classes = Classes.objects.all().order_by("name")
    return render(request, "class.html", {"classes": classes})

def seating(request):
    students = Student.objects.all().order_by('inclass', 'rollno')
    grouped = defaultdict(list)
    sections = set()

    for student in students:
        grouped[student.inclass].append(student)
        sections.add(student.inclass)

    grouped_students = dict(grouped)
    

    classes = Classes.objects.all().order_by("name")

    return render(request, "seating.html", {
        "grouped_students": grouped_students,
        "classes": classes  ,
        "sections": sorted(sections),
    })

def about(request):
    
    return render(request,"about.html")
