from django.db.models import Count
from django.db.models import Q
from django.conf import settings
from django.db import DatabaseError
from django.shortcuts import render, redirect, get_object_or_404
import datetime
import openpyxl
import os

import pandas as pd

from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import accuracy_score, confusion_matrix, classification_report
from sklearn.metrics import accuracy_score

from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import VotingClassifier
# Create your views here.
from Remote_User.models import ClientRegister_Model,detect_cyber_threat,detection_ratio,detection_accuracy


def _training_dataset_path():
    return os.path.join(settings.BASE_DIR, "IIoT_Network_Datasets.csv")


def _read_only_sqlite_on_vercel():
    engine = settings.DATABASES['default']['ENGINE']
    return os.getenv('VERCEL') == '1' and engine.endswith('sqlite3')

def login(request):


    if request.method == "POST" and 'submit1' in request.POST:

        username = request.POST.get('username')
        password = request.POST.get('password')
        try:
            enter = ClientRegister_Model.objects.get(username=username,password=password)
            request.session["userid"] = enter.id

            return redirect('ViewYourProfile')
        except:
            pass

    return render(request,'RUser/login.html')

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


        dataset = pd.read_csv(_training_dataset_path(), encoding='latin-1')

        def apply_results(label):
            if (label == 0):
                return 0  # Packet Drop
            elif (label == 1):
                return 1  # Packet hijacking

        dataset['Results'] = dataset['attack'].apply(apply_results)

        cv = CountVectorizer()

        x = dataset['pid'].apply(str)
        y = dataset['Results']

        cv = CountVectorizer()

        print(x)
        print("Y")
        print(y)

        x = cv.fit_transform(x)
        models = []
        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(x, y, test_size=0.20)
        X_train.shape, X_test.shape, y_train.shape

        print("Naive Bayes")

        from sklearn.naive_bayes import MultinomialNB
        NB = MultinomialNB()
        NB.fit(X_train, y_train)
        predict_nb = NB.predict(X_test)
        naivebayes = accuracy_score(y_test, predict_nb) * 100
        print(naivebayes)
        print(confusion_matrix(y_test, predict_nb))
        print(classification_report(y_test, predict_nb))
        models.append(('naive_bayes', NB))

        # SVM Model
        print("SVM")
        from sklearn import svm
        lin_clf = svm.LinearSVC()
        lin_clf.fit(X_train, y_train)
        predict_svm = lin_clf.predict(X_test)
        svm_acc = accuracy_score(y_test, predict_svm) * 100
        print(svm_acc)
        print("CLASSIFICATION REPORT")
        print(classification_report(y_test, predict_svm))
        print("CONFUSION MATRIX")
        print(confusion_matrix(y_test, predict_svm))
        models.append(('svm', lin_clf))

        print("Logistic Regression")

        from sklearn.linear_model import LogisticRegression
        reg = LogisticRegression(random_state=0, solver='lbfgs').fit(X_train, y_train)
        y_pred = reg.predict(X_test)
        print("ACCURACY")
        print(accuracy_score(y_test, y_pred) * 100)
        print("CLASSIFICATION REPORT")
        print(classification_report(y_test, y_pred))
        print("CONFUSION MATRIX")
        print(confusion_matrix(y_test, y_pred))
        models.append(('logistic', reg))

        classifier = VotingClassifier(models)
        classifier.fit(X_train, y_train)
        y_pred = classifier.predict(X_test)

        pid1 = [pid]
        vector1 = cv.transform(pid1).toarray()
        predict_text = classifier.predict(vector1)

        pred = str(predict_text).replace("[", "")
        pred1 = pred.replace("]", "")

        prediction = int(pred1)

        if prediction == 0:
            val = 'Packet Drop'
        elif prediction == 1:
            val = 'Packet Hijacking'


        print(val)
        print(pred1)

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
        
        store_threat(pid, val, src_ip_address, dst_ip_address)

        return render(request, 'RUser/Predict_Cyber_Threat_Type.html',{'objs': val})
    return render(request, 'RUser/Predict_Cyber_Threat_Type.html')



import pandas as pd
from django.shortcuts import render
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.ensemble import VotingClassifier
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn import svm
from sklearn.linear_model import LogisticRegression

from blockchain.connect_blockchain import store_threat


def Upload_Dataset_Detect(request):

    if request.method == "POST":

        try:
            file = request.FILES['dataset_file']

            # read uploaded dataset
            df = pd.read_csv(file)

            # load training dataset
            dataset = pd.read_csv(_training_dataset_path(), encoding='latin-1')

            dataset['Results'] = dataset['attack'].apply(lambda x: 0 if x == 0 else 1)

            cv = CountVectorizer()

            x = dataset['pid'].astype(str)
            y = dataset['Results']

            x = cv.fit_transform(x)

            from sklearn.model_selection import train_test_split
            X_train, X_test, y_train, y_test = train_test_split(x, y, test_size=0.2)

            # train models
            NB = MultinomialNB().fit(X_train, y_train)
            SVM = svm.LinearSVC().fit(X_train, y_train)
            LR = LogisticRegression(max_iter=1000).fit(X_train, y_train)

            classifier = VotingClassifier([
                ('nb', NB),
                ('svm', SVM),
                ('lr', LR)
            ])

            classifier.fit(X_train, y_train)

            # detect first column automatically
            column_name = df.columns[0]

            output = """
            <table border="1">
            <tr>
                <th>PID</th>
                <th>Prediction</th>
            </tr>
            """

            for i, row in df.iterrows():

                pid = str(row[column_name])

                vector = cv.transform([pid]).toarray()

                prediction = classifier.predict(vector)[0]

                if prediction == 0:
                    result = "Packet Drop"
                else:
                    result = "Packet Hijacking"

                output += f"<tr><td>{pid}</td><td>{result}</td></tr>"

                # store in blockchain
                store_threat(pid, result, "NA", "NA")

            output += "</table>"

            return render(request, "RUser/UploadDataset.html", {"result": output})

        except Exception as e:

            return render(request, "RUser/UploadDataset.html",
                          {"result": f"<b>Error:</b> {str(e)}"})

    return render(request, "RUser/UploadDataset.html")
