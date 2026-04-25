from django.urls import path
from . import views

urlpatterns = [

    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    

    path('', views.HistoryListView.as_view(), name='history_list'),
    path('create/', views.HistoryCreateView.as_view(), name='history_create'),
    path('<int:pk>/update/', views.HistoryUpdateView.as_view(), name='history_update'),
    path('<int:pk>/delete/', views.history_delete, name='history_delete'),
    

    path('directions/', views.DirectionListView.as_view(), name='direction_list'),
    path('directions/create/', views.DirectionCreateView.as_view(), name='direction_create'),
    path('directions/<int:pk>/update/', views.DirectionUpdateView.as_view(), name='direction_update'),
    path('directions/<int:pk>/delete/', views.direction_delete, name='direction_delete'),
    

    path('vehicletypes/', views.VehicleTypeListView.as_view(), name='vehicletype_list'),
    path('vehicletypes/create/', views.VehicleTypeCreateView.as_view(), name='vehicletype_create'),
    path('vehicletypes/<int:pk>/update/', views.VehicleTypeUpdateView.as_view(), name='vehicletype_update'),
    path('vehicletypes/<int:pk>/delete/', views.vehicletype_delete, name='vehicletype_delete'),
    

    path('intersections/', views.IntersectionListView.as_view(), name='intersection_list'),
    path('intersections/create/', views.IntersectionCreateView.as_view(), name='intersection_create'),
    path('intersections/<int:pk>/update/', views.IntersectionUpdateView.as_view(), name='intersection_update'),
    path('intersections/<int:pk>/delete/', views.intersection_delete, name='intersection_delete'),
    

    path('passagedetails/', views.PassageDetailListView.as_view(), name='passagedetail_list'),
    path('passagedetails/create/', views.PassageDetailCreateView.as_view(), name='passagedetail_create'),
    path('passagedetails/<int:pk>/update/', views.PassageDetailUpdateView.as_view(), name='passagedetail_update'),
    path('passagedetails/<int:pk>/delete/', views.passagedetail_delete, name='passagedetail_delete'),
]
