
from django.db.models import  Count, Avg
from django.conf import settings
from django.db import DatabaseError
from django.shortcuts import render, redirect
from django.db.models import Count
from django.db.models import Q
import datetime
import xlwt
from django.http import HttpResponse
import numpy as np
import os

import pandas as pd

# Create your views here.
from Remote_User.models import ClientRegister_Model,detect_cyber_threat,detection_ratio,detection_accuracy
from block_hunter.ml import calculate_model_accuracies


def _training_dataset_path():
    return os.path.join(settings.BASE_DIR, "IIoT_Network_Datasets.csv")


def _labeled_dataset_path():
    return os.path.join(settings.BASE_DIR, "Labled_data.csv")


def serviceproviderlogin(request):
    if request.method == "POST":
        admin = request.POST.get('username')
        password = request.POST.get('password')
        if admin == "Admin" and password == "Admin":
            detection_accuracy.objects.all().delete()
            return redirect('View_Remote_Users')
        else:
            return render(request, 'SProvider/serviceproviderlogin.html', {
                'error': 'Access Denied: Invalid Security Key. Please check your credentials.'
            })

    return render(request, 'SProvider/serviceproviderlogin.html')

def View_Cyber_Threat_Type_Ratio(request):
    detection_ratio.objects.all().delete()
    rratio = ""
    kword = 'Packet Drop'
    print(kword)
    obj = detect_cyber_threat.objects.all().filter(Q(Prediction=kword))
    obj1 = detect_cyber_threat.objects.all()
    count = obj.count();
    count1 = obj1.count();
    ratio = (count / count1) * 100 if count1 else 0
    if ratio != 0:
        detection_ratio.objects.create(names=kword, ratio=ratio)

    ratio12 = ""
    kword12 = 'Packet Hijacking'
    print(kword12)
    obj12 = detect_cyber_threat.objects.all().filter(Q(Prediction=kword12))
    obj112 = detect_cyber_threat.objects.all()
    count12 = obj12.count();
    count112 = obj112.count();
    ratio12 = (count12 / count112) * 100 if count112 else 0
    if ratio12 != 0:
        detection_ratio.objects.create(names=kword12, ratio=ratio12)

    obj = detection_ratio.objects.all()
    return render(request, 'SProvider/View_Cyber_Threat_Type_Ratio.html', {'objs': obj})

def View_Remote_Users(request):
    try:
        obj=ClientRegister_Model.objects.all()
        return render(request,'SProvider/View_Remote_Users.html',{'objects':obj})
    except DatabaseError:
        return render(request, 'SProvider/serviceproviderlogin.html', {
            'error': 'The database is not ready for this deployment yet. Configure DATABASE_URL and redeploy.',
        })

def ViewTrendings(request):
    topic = detect_cyber_threat.objects.values('topics').annotate(dcount=Count('topics')).order_by('-dcount')
    return  render(request,'SProvider/ViewTrendings.html',{'objects':topic})

def charts(request,chart_type):
    chart1 = detection_ratio.objects.values('names').annotate(dcount=Avg('ratio'))
    return render(request,"SProvider/charts.html", {'form':chart1, 'chart_type':chart_type})

def charts1(request,chart_type):
    chart1 = detection_accuracy.objects.values('names').annotate(dcount=Avg('ratio'))
    return render(request,"SProvider/charts1.html", {'form':chart1, 'chart_type':chart_type})

def View_Prediction_Of_Cyber_Threat_Type(request):
    obj =detect_cyber_threat.objects.all()
    return render(request, 'SProvider/View_Prediction_Of_Cyber_Threat_Type.html', {'list_objects': obj})

def likeschart(request,like_chart):
    charts =detection_accuracy.objects.values('names').annotate(dcount=Avg('ratio'))
    return render(request,"SProvider/likeschart.html", {'form':charts, 'like_chart':like_chart})


def Download_Predicted_DataSets(request):

    response = HttpResponse(content_type='application/ms-excel')
    # decide file name
    response['Content-Disposition'] = 'attachment; filename="Predicted_Data.xls"'
    # creating workbook
    wb = xlwt.Workbook(encoding='utf-8')
    # adding sheet
    ws = wb.add_sheet("sheet1")
    # Sheet header, first row
    row_num = 0
    font_style = xlwt.XFStyle()
    # headers are bold
    font_style.font.bold = True
    # writer = csv.writer(response)
    obj = detect_cyber_threat.objects.all()
    data = obj  # dummy method to fetch data.
    for my_row in data:
        row_num = row_num + 1

        ws.write(row_num, 0, my_row.pid, font_style)
        ws.write(row_num, 1, my_row.ptime, font_style)
        ws.write(row_num, 2, my_row.src_ip_address, font_style)
        ws.write(row_num, 3, my_row.dst_ip_address, font_style)
        ws.write(row_num, 4, my_row.frame_protos, font_style)
        ws.write(row_num, 5, my_row.src_port, font_style)
        ws.write(row_num, 6, my_row.dst_port, font_style)
        ws.write(row_num, 7, my_row.bytes_trans, font_style)
        ws.write(row_num, 8, my_row.protocol, font_style)
        ws.write(row_num, 9, my_row.Date1, font_style)
        ws.write(row_num, 10, my_row.Prediction, font_style)


    wb.save(response)
    return response

def train_model(request):
    detection_accuracy.objects.all().delete()
    accuracy_rows, dataset = calculate_model_accuracies()
    for name, ratio in accuracy_rows:
        detection_accuracy.objects.create(names=name, ratio=ratio)

    labeled = _labeled_dataset_path()
    dataset.to_csv(labeled, index=False)
    dataset.to_markdown

    obj = detection_accuracy.objects.all()
    return render(request,'SProvider/train_model.html', {'objs': obj})
