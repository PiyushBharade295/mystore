from django.urls import path  
from . import views  

urlpatterns = [  
    path('', views.home, name='home'),  
    path('about/', views.about, name='about'),  
    path('pricing/', views.pricing, name='pricing'),  
    path('privacypolicy/', views.privacypolicy, name='privacypolicy'),  
    path('contact/', views.contact, name='contact'),  
    path('feedback/', views.feedback, name='feedback'),  
    path('profile/', views.profile, name='profile'),  

    path("pay/", views.createorder, name="createorder"),
    path("verify/", views.verifypayment, name="verifypayment"),
    path("payment-success/", views.success_page, name="success_page"),

    path('search/', views.search_results, name='search_results'),

    path("dashboard/", views.dashboard, name="dashboard"),


    path('chatbot/', views.chatbot, name='chatbot'),  

    path('product/<int:pid>/', views.product_detail, name='product_detail'),


    path('clothing/', views.clothing, name='clothing'),  
    path('ornaments/', views.ornaments, name='ornaments'),  
    path('shoes/', views.shoes, name='shoes'),  
    path('trending/', views.trending, name='trending'),  
    path('airecommendations/', views.airecommendations, name='airecommendations'),  

    path('mygallery/', views.mygallery, name='mygallery'),
    path('upload_image/', views.upload_image, name='upload_image'),
    path('capture_image/', views.capture_image, name='capture_image'),    
    path('delete_image/<int:image_id>/', views.delete_image, name='delete_image'),


    path('user_login/', views.user_login, name='user_login'),
    path('user_logout/', views.user_logout, name='user_logout'),
    path('user_register/', views.user_register, name='user_register'),

# Admin
    path('adminhome/', views.adminhome, name='adminhome'),
    path('adminorders/', views.adminorders, name='adminorders'),
    path('adminfeedback/', views.adminfeedback, name='adminfeedback'),
    path('admintrends/', views.admintrends, name='admintrends'),

    path('adminproductlist/', views.adminproductlist, name='adminproductlist'),
    path('adminuploadproduct/', views.adminuploadproduct, name='adminuploadproduct'),

    path('admineditproduct/<int:pid>/', views.admineditproduct, name='admineditproduct'),


]






# ref

"""
from django.urls import path
from . import views

urlpatterns = [
    path("", views.welcome, name="welcome"),
    path("viewNodes/", views.viewNodes, name="viewNodes"),
    path("viewNodeData/", views.viewNodeData, name="viewNodeData"),
    path("viewclusterData/", views.viewclusterData, name="viewclusterData"),
    path("addnode/", views.addnode, name="addnode"),
    path("addcluster/", views.addcluster, name="addcluster"),


    path('user_login/', views.user_login, name='user_login'),
    path('user_logout/', views.user_logout, name='user_logout'),
    path('user_register/', views.user_register, name='user_register'),

    path('sensor_data/', views.sensor_data, name='sensor_data'),
    path('read_sensor_data/', views.read_sensor_data, name='read_sensor_data'),
    path('apikeyGen/', views.your_view_function, name='your_view_function'),

    # path("contact/", views.contact, name="ContactUs"),
    # # path("products/<int:myid>", views.productView, name="ProductView"),
    # path("products/<str:myslug>", views.productView, name="ProductView"),
]

"""