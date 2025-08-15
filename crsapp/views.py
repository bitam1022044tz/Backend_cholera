from django.shortcuts import render
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import MyTokenObtainPairSerializer
from rest_framework import generics, permissions, viewsets
from rest_framework.permissions import IsAdminUser, IsAuthenticated
from .serializers import *
from django.contrib.auth import get_user_model
from rest_framework.exceptions import PermissionDenied
from rest_framework import viewsets
from .models import *


User = get_user_model()


# Create your views here.


# login view
class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer



# user view 
class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]




# doctor-patients view
class PatientViewSet(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        # Make sure this user is a doctor
        try:
            doctor = Doctor.objects.get(user=user)
        except Doctor.DoesNotExist:
            return user  # Return empty queryset if not a doctor

        health_center = doctor.health_center

        # Return patients linked to this health center through CaseReports
        return Patient.objects.filter(
            casereport__health_center=health_center
        ).distinct()



# sheha anaview patients wake
class PatientViewSetsheha(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        # Make sure this user is a sheha
        try:
            sheha = Sheha.objects.get(user=user)
        except Sheha.DoesNotExist:
            return []  # Return empty queryset if not a doctor

        street = sheha.street

        # Return patients linked to sheha street 
        return Patient.objects.filter(
            street=street
        ).distinct()
    

# kuona patients wote
class PatientView(viewsets.ModelViewSet):
    serializer_class = PatientSerializer
    queryset = Patient.objects.all()
    permission_classes = [IsAuthenticated]


# case report zote
class CaseReportView(viewsets.ModelViewSet):
    serializer_class = CaseSerializer
    queryset = CaseReport.objects.all()
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        if user.role == Roles.Sheha:
            sheha_street = Sheha.objects.get(user=user).street
            return CaseReport.objects.filter(patient__street=sheha_street)
        elif user.role == Roles.Doctor:
            doctor = Doctor.objects.get(user=user)
            return CaseReport.objects.filter(doctor=doctor)
        elif user.role == Roles.HealthSupervisor:
            return CaseReport.objects.all()
        


class ShehaStreetListView(generics.ListAPIView):
    serializer_class = StreetSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user

        # Ensure user is Sheha
        if getattr(user, 'role', None) != 'Sheha':
            raise PermissionDenied("You do not have permission to view these streets.")

        # Get Sheha object for the logged-in user
        sheha = Sheha.objects.filter(user=user).first()
        if not sheha:
            raise PermissionDenied("No street assigned to you.")

        # Return only the street assigned to this Sheha
        return Street.objects.filter(id=sheha.street_id)


class DoctorListView(generics.ListAPIView):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [permissions.IsAuthenticated]

class HealthCenterListView(generics.ListAPIView):
    queryset = HealthCenter.objects.all()
    serializer_class = HealthCenterSerializer    
    permission_classes = [permissions.IsAuthenticated]