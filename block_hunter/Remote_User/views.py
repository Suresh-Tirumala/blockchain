from django.db.models import Count
from django.db.models import Q
from django.conf import settings
from django.db import DatabaseError
from django.shortcuts import render, redirect, get_object_or_404
import datetime
import openpyxl
import os

import pandas as pd

# Create your views here.
from Remote_User.models import ClientRegister_Model,detect_cyber_threat,detection_ratio,detection_accuracy
from block_hunter.ml import predict_pid, predict_pid_batch


def _training_dataset_path():
    return os.path.join(settings.BASE_DIR, "IIoT_Network_Datasets.csv")


def _read_only_sqlite_on_vercel():
    engine = settings.DATABASES['default']['ENGINE']
    return os.getenv('VERCEL') == '1' and engine.endswith('sqlite3')

def login(request):
    context = {}

    if request.method == "POST" and 'submit1' in request.POST:

        username = request.POST.get('username', '').strip()
        password = request.POST.get('password')
        try:
            enter = ClientRegister_Model.objects.get(username=username,password=password)
            request.session["userid"] = enter.id

            return redirect('ViewYourProfile')
        except ClientRegister_Model.DoesNotExist:
            context['error'] = "Invalid username or password."
            context['form_data'] = {'username': username}
        except DatabaseError:
            context['error'] = (
                "Login is temporarily unavailable because the database is not ready "
                "for this deployment yet. Configure DATABASE_URL in Vercel and redeploy."
            )
            context['form_data'] = {'username': username}

    return render(request,'RUser/login.html', context)

def Add_DataSet_Details(request):

    return render(request, 'RUser/Add_DataSet_Details.html', {"excel_data": ''})


def Register1(request):
    context = {}
    if request.method == "POST":
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        phoneno = request.POST.get('phoneno', '').strip()
        country = request.POST.get('country', '').strip()
        state = request.POST.get('state', '').strip()
        city = request.POST.get('city', '').strip()

        context['form_data'] = {
            'username': username,
            'email': email,
            'phoneno': phoneno,
            'country': country,
            'state': state,
            'city': city,
        }

        if _read_only_sqlite_on_vercel():
            context['error'] = (
                "Registration is temporarily unavailable on this deployment because "
                "SQLite is read-only on Vercel. Configure a PostgreSQL DATABASE_URL "
                "in Vercel and redeploy."
            )
            return render(request, 'RUser/Register1.html', context)

        try:
            if ClientRegister_Model.objects.filter(username=username).exists():
                context['error'] = "That username is already taken. Please choose another one."
                return render(request, 'RUser/Register1.html', context)

            if ClientRegister_Model.objects.filter(email=email).exists():
                context['error'] = "That email is already registered. Please sign in instead."
                return render(request, 'RUser/Register1.html', context)

            ClientRegister_Model.objects.create(
                username=username,
                email=email,
                password=password,
                phoneno=phoneno,
                country=country,
                state=state,
                city=city,
            )
        except DatabaseError:
            context['error'] = (
                "We couldn't create your account because the database is not available "
                "for writes in this environment yet. Add a PostgreSQL DATABASE_URL in "
                "Vercel and redeploy."
            )
            return render(request, 'RUser/Register1.html', context)

        context = {'success': "Account created successfully. You can sign in now."}
        return render(request, 'RUser/Register1.html', context)
    else:
        return render(request,'RUser/Register1.html', context)

def ViewYourProfile(request):
    userid = request.session.get('userid')
    if not userid:
        return redirect('login')
    obj = ClientRegister_Model.objects.get(id= userid)
    return render(request,'RUser/ViewYourProfile.html',{'object':obj})

from blockchain.connect_blockchain import store_threat

def Predict_Cyber_Threat_Type(request):
    if request.method == "POST":
        pid= request.POST.get('pid')
        ptime= request.POST.get('ptime')
        src_ip_address= request.POST.get('src_ip_address')
        dst_ip_address= request.POST.get('dst_ip_address')
        frame_protos= request.POST.get('frame_protos')
        src_port= request.POST.get('src_port')
        dst_port= request.POST.get('dst_port')
        bytes_trans= request.POST.get('bytes_trans')
        protocol= request.POST.get('protocol')
        Date1= request.POST.get('Date1')

        _, val = predict_pid(pid)

        warning = None
        try:
            detect_cyber_threat.objects.create(
            pid=pid,
            ptime=ptime,
            src_ip_address=src_ip_address,
            dst_ip_address=dst_ip_address,
            frame_protos=frame_protos,
            src_port=src_port,
            dst_port=dst_port,
            bytes_trans=bytes_trans,
            protocol=protocol,
            Date1=Date1,
            Prediction=val)
        except DatabaseError:
            warning = (
                "Prediction completed, but the database record could not be saved. "
                "Configure DATABASE_URL in Vercel to persist prediction history."
            )

        store_threat(pid, val, src_ip_address, dst_ip_address)

        return render(request, 'RUser/Predict_Cyber_Threat_Type.html',{'objs': val, 'warning': warning})
    return render(request, 'RUser/Predict_Cyber_Threat_Type.html')



import pandas as pd
from django.shortcuts import render

from blockchain.connect_blockchain import store_threat


def Upload_Dataset_Detect(request):

    if request.method == "POST":

        try:
            file = request.FILES['dataset_file']

            # read uploaded dataset
            df = pd.read_csv(file)

            # detect first column automatically
            column_name = df.columns[0]
            predictions = predict_pid_batch(df[column_name].astype(str).tolist())

            output = """
            <table border="1">
            <tr>
                <th>PID</th>
                <th>Prediction</th>
            </tr>
            """

            for prediction_row in predictions:
                pid = prediction_row["pid"]
                result = prediction_row["label"]

                output += f"<tr><td>{pid}</td><td>{result}</td></tr>"

                # store in blockchain
                store_threat(pid, result, "NA", "NA")

            output += "</table>"

            return render(request, "RUser/UploadDataset.html", {"result": output})

        except Exception as e:

            return render(request, "RUser/UploadDataset.html",
                          {"result": f"<b>Error:</b> {str(e)}"})

    return render(request, "RUser/UploadDataset.html")
