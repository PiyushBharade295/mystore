from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout, logout
from django.contrib.auth.decorators import login_required

from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import FileSystemStorage

from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.db.models import Q
from django.db.models import Count


import re
from html.parser import HTMLParser


from datetime import datetime, timedelta
import time
# import uuid, random, ast
import base64, json, re, markdown

from io import BytesIO

from django.conf import settings
from django.core.mail import send_mail

# import razorpay

GENAI_API_KEY_VALUE = settings.GEMINI_API_KEY

import google.generativeai as genai

genai.configure(api_key=GENAI_API_KEY_VALUE)

from .models import Userprofile, Userimages, Chatbot, Product, Payment, Feedback

# Initialize Razorpay Client
# razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID,settings.RAZORPAY_KEY_SECRET))

####################################################################################################

# @login_required(login_url='user_login')
# def adminhome(request):
#     return render(request, 'mystoreapp/admin/adminhome.html')


@login_required(login_url='user_login')
def adminhome(request):
    # Get category-wise product count
    category_counts = Product.objects.values('category').annotate(count=Count('category'))

    # Overall statistics
    total_products = Product.objects.count()
    total_categories = Product.objects.values('category').distinct().count()
    total_clicks = Product.objects.aggregate(total_clicks=Count('clickcount'))['total_clicks']

    context = {
        'category_counts': category_counts,
        'total_products': total_products,
        'total_categories': total_categories,
        'total_clicks': total_clicks or 0
    }

    return render(request, 'mystoreapp/admin/adminhome.html', context)





@login_required(login_url='user_login')
def adminorders(request):
    transactions = Payment.objects.order_by('-created_at')
    return render(request, 'mystoreapp/admin/adminorders.html', {'transactions': transactions})



@login_required(login_url='user_login')
def adminfeedback(request):
    # Fetch all previous feedback from this user
    user_feedbacks = Feedback.objects.order_by('-created_at')

    return render(request, "mystoreapp/admin/adminfeedback.html", {"user_feedbacks": user_feedbacks})



@login_required(login_url='user_login')
def adminproductlist(request):
    products = Product.objects.all().order_by(
        '-timestamp')  # Get latest products
    return render(request, 'mystoreapp/admin/adminproductlist.html',
                  {'products': products})

@login_required(login_url='user_login')
def admineditproduct(request, pid):
    product = get_object_or_404(Product, pid=pid)

    if request.method == 'POST':
        # Update the product with new data
        product.title = request.POST.get('title', product.title)
        product.description = request.POST.get('description',
                                               product.description)
        product.category = request.POST.get('category', product.category)
        product.price = request.POST.get('price', product.price)
        product.keywords = request.POST.get('keywords', product.keywords)
        product.visiblity = request.POST.get('visiblity', product.visiblity)
        product.b64img = request.FILES.get(
            'b64img', product.b64img)  # Handle image upload

        product.save()

        return redirect('adminproductlist'
                        )  # Redirect to the product list page after saving

    return render(request, 'mystoreapp/admin/admineditproduct.html',
                  {'product': product})

@login_required(login_url='user_login')
def adminuploadproduct(request):
    if request.method == 'POST':
        # Get data from the form
        title = request.POST.get('title')
        rawdescription = request.POST.get('description')
        category = request.POST.get('category')
        price = request.POST.get('price')
        price = price.replace("₹", "")
        price = price.replace(",", "")
        newkeywords = request.POST.get('keywords')

        keywordPrompt = f"generate keyword for this product info and in response strictly only give python list, Product Info:{title};{rawdescription};{category};{price} keyword List:\n"
        keywords = str(gptAI(keywordPrompt))
        keywords = keywords.replace("```python", "")
        keywords = keywords.replace("```", "")

        print(f"keywordPrompt:{keywordPrompt}")
        print(f"keywords:{keywords}")

        descriptionPrompt = f"generate a proper html description for this product info and in response strictly only give html body code, Product Info:{title};{rawdescription};{category};{price} html body code:\n"
        description = str(gptAI(descriptionPrompt))
        description = description.replace("```html", "")
        description = description.replace("```", "")
        description = description.replace("<body>", "<div>")
        description = description.replace("</body>", "</div>")
        print(f"keywordPrompt:{descriptionPrompt}")
        print(f"description:{description}")

        # Handle image upload (base64 encoding)
        image_file = request.FILES.get('b64img')

        if image_file:
            # Convert the image file to base64
            image_data = base64.b64encode(image_file.read()).decode('utf-8')
        else:
            image_data = ""

        # Create and save the new product in the database
        product = Product.objects.create(
            title=title,
            description=description,
            category=category,
            price=price,
            b64img=f"data:image/jpeg;base64,{image_data}",
            keywords=keywords)

        # Redirect to a success page or product listing page
        return redirect(
            'adminproductlist')  # assuming 'adminproductlist' is a defined URL

    return render(request, 'mystoreapp/admin/adminuploadproduct.html')

@login_required(login_url='user_login')
def admintrends(request):
    trending_products = Product.objects.order_by('-clickcount')[:10]  # Get top 10 trending products
    return render(request, 'mystoreapp/admin/admintrends.html', {'products': trending_products, 'pagetitle': "Trending Products"})

@login_required(login_url='user_login')
def trending(request):
    trending_products = Product.objects.order_by('-clickcount')[:10]  # Get top 10 trending products
    return render(request, 'mystoreapp/product.html', {'products': trending_products, 'pagetitle': "Trending Products"})



@login_required(login_url='user_login')
def home(request):
    if request.user.is_superuser or request.user.username == "admin":
        return redirect('adminhome')
    else:
        newProducts = Product.objects.order_by('-timestamp')[:4]  # Latest 8 products
        trendingProducts = Product.objects.order_by('-clickcount')[:4]  # Top 8 by clicks

        # Fetch most bought products by counting transactions
        mostBoughtProducts = (
            Product.objects.annotate(buyCount=Count('payment'))
            .order_by('-buyCount')[:4]  # Top 8 by purchase count
        )

        context = {
            "newProducts": newProducts,
            "trendingProducts": trendingProducts,
            "mostBoughtProducts": mostBoughtProducts

        }

        # Pass the products to the template
        return render(request, 'mystoreapp/home.html', context)



def search_results(request):
    query = request.GET.get('q', '')
    products = []

    if query:
        # Search in title, description, category, and keywords
        products = Product.objects.filter(
            Q(title__icontains=query) |
            # Q(description__icontains=query) |
            Q(category__icontains=query) |
            Q(keywords__icontains=query)
        )

    # return render(request, 'search_results.html', {'products': products, 'query': query})
    return render(request, 'mystoreapp/product.html', {'products': products, 'pagetitle': f"Search Result for {query}"})


def about(request):
    return render(request, 'mystoreapp/about.html')


def pricing(request):
    return render(request, 'mystoreapp/pricing.html')


def privacypolicy(request):
    return render(request, 'mystoreapp/privacy_policy.html')

@login_required(login_url='user_login')
def contact(request):
    return render(request, 'mystoreapp/contact.html')

@login_required(login_url='user_login')
def feedback(request):
    user = request.user  # Get logged-in user

    if request.method == "POST":
        message = request.POST.get("message", "*")  # Only message input (name & email auto-filled)
        submission_time = datetime.now().strftime("%d %B %Y, %I:%M %p")

        # Save feedback to DB (always)
        Feedback.objects.create(username=user.username, email=user.email, message=message)

        # Send email notification (silently fail if error)
        try:
            email_subject = f"New Feedback from {user.username} | MyStore"
            email_body = (
                f"You have received new feedback on MyStore.\n"
                f"{'─' * 40}\n"
                f"👤 Name     : {user.username}\n"
                f"📧 Email    : {user.email}\n"
                f"🕐 Date     : {submission_time}\n"
                f"{'─' * 40}\n"
                f"💬 Message:\n{message}\n"
                f"{'─' * 40}\n"
                f"Login to Admin Panel to view all feedback:\n"
                f"http://127.0.0.1:8000/admin/\n"
            )
            send_mail(
                subject=email_subject,
                message=email_body,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.FEEDBACK_NOTIFY_EMAIL],
                fail_silently=False,
            )
            print(f"[Feedback] Email sent to {settings.FEEDBACK_NOTIFY_EMAIL}")
        except Exception as e:
            print(f"[Feedback] Email failed (feedback still saved): {e}")

        return redirect("feedback")  # Redirect to clear form after submission

    # Fetch all previous feedback from this user
    user_feedbacks = Feedback.objects.filter(username=user.username).order_by('-created_at')

    return render(request, "mystoreapp/feedback.html", {"user_feedbacks": user_feedbacks, "user": user})


# def createorder(request):
#     if request.method == "POST":
#         amount = int(request.POST.get("amount")) * 100  # Razorpay expects amount in paise

#         # Create an order
#         data = {"amount": amount, "currency": "INR", "payment_capture": 1}
#         order = razorpay_client.order.create(data)

#         # Save order details in the database
#         payment = Payment(order_id=order['id'], amount=amount / 100)
#         payment.save()

#         return JsonResponse(order)  # Send order details to frontend

#     return render(request, "mystoreapp/payment.html", {"key": settings.RAZORPAY_KEY_ID})

# @login_required(login_url='user_login')
# def createorder(request):
#     if request.method == "GET":
#         pid = request.GET.get("pid")
#         product = get_object_or_404(Product, pid=pid)
#         return render(request, "mystoreapp/payment.html", {"product": product})

#     elif request.method == "POST":
#         try:
#             pid = request.POST.get("pid")

#             # Get the logged-in user's ID
#             user = get_object_or_404(
#                 Userprofile,
#                 email=request.user.email)  # Fetch user profile by email

#             product = get_object_or_404(Product, pid=pid)
#             amount = float(product.price)  # Convert price to float
#             order_id = f"ORD_{pid}_{int(time.time())}"

#             # Save payment
#             payment = Payment(order_id=order_id, user=user, amount=amount)
#             payment.save()

#             return redirect("success_page")  # Redirect to success page

#         except Exception as e:
#             return JsonResponse({
#                 "success": False,
#                 "message": str(e)
#             },
#                                 status=500)


@login_required(login_url='user_login')
def createorder(request):
    """
    Handles order creation:
    - GET: Fetches the product and renders the payment page.
    - POST: Processes payment and saves order details.
    """

    if request.method == "GET":
        pid = request.GET.get("pid")
        product = get_object_or_404(Product, pid=pid)
        return render(request, "mystoreapp/payment.html", {"product": product})

    elif request.method == "POST":
        try:
            pid = request.POST.get("pid")
            product = get_object_or_404(Product, pid=pid)

            # Get the logged-in user's profile
            user = get_object_or_404(Userprofile, email=request.user.email)

            # Generate unique order ID
            order_id = f"ORD_{pid}_{int(time.time())}"

            # Save payment with linked product
            payment = Payment(order_id=order_id, user=user, product=product, amount=product.price)
            payment.save()

            return redirect("success_page")  # Redirect to success page

        except Exception as e:
            return JsonResponse({
                "success": False,
                "message": f"Order creation failed: {str(e)}"
            }, status=500)




@login_required(login_url='user_login')
def success_page(request):
    return render(request, "mystoreapp/success.html")

@login_required(login_url='user_login')
def verifypayment(request):
    if request.method == "POST":
        data = request.POST
        payment_id = data.get("razorpay_payment_id")
        order_id = data.get("razorpay_order_id")
        signature = data.get("razorpay_signature")

        try:
            # razorpay_client.utility.verify_payment_signature({
            #     'razorpay_order_id':
            #     order_id,
            #     'razorpay_payment_id':
            #     payment_id,
            #     'razorpay_signature':
            #     signature
            # })

            payment = Payment.objects.get(order_id=order_id)
            payment.payment_id = payment_id
            payment.status = "Paid"
            payment.save()

            return JsonResponse({"status": "success"})

        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})

    return JsonResponse({"status": "error", "message": "Invalid Request"})


def remove_html_tags(text):
    clean_text = re.sub(r'<.*?>', '', text)
    return clean_text


def markdown_to_html(md_text):
    # Convert Markdown text to HTML
    html_text = markdown.markdown(md_text)
    return html_text



class HTMLTextExtractor(HTMLParser):
    """
    A custom HTML parser that extracts text content while handling <a> tags separately.
    """

    def __init__(self) -> None:
        super().__init__()
        self.result: list[str] = []
        self.currentLink: str = ""

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            for attr, value in attrs:
                if attr == "href" and value:
                    self.currentLink = value

    def handle_endtag(self, tag: str):
        if tag == "a" and self.currentLink:
            self.result.append(f" (Link: {self.currentLink})")
            self.currentLink = ""

    def handle_data(self, data: str):
        self.result.append(data)

    def get_text(self) -> str:
        return "".join(self.result)

def removeHtmlTags(htmlText):
    """
    Removes HTML tags from a given string but retains text content.
    If <a> tag is found, it keeps the href value and marks it as a link.

    :param htmlText: The input string containing HTML
    :return: A plain text string with <a> links preserved
    """
    try:
        # Decode HTML entities like &amp;, &lt;, etc.
        htmlText = re.sub(r"&nbsp;", " ", htmlText)

        parser = HTMLTextExtractor()
        parser.feed(htmlText)
        return parser.get_text().strip()

    except Exception as e:
        return f"Error processing HTML: {str(e)}"



def getCleanMessages(messages):
    """
    Extracts 'query' and cleaned 'response' (without HTML) from a QuerySet.
    :param messages: QuerySet -> Django QuerySet containing 'query' and 'response' fields.
    :return: List[Dict[str, Any]] -> List of dictionaries with 'query' and cleaned 'response'.
    """
    try:
        return [
            {
                "query": msg["query"],
                "response": removeHtmlTags(msg["response"])
            }
            for msg in messages.values("query", "response")
        ]
    except Exception as e:
        print(f"Error in getCleanMessages: {e}")
        return []




# @login_required(login_url='user_login')
# def chatbot(request):
#     if request.method == "POST":
#         # Retrieve the username from the form, defaulting to 'Guest' if not provided
#         username = request.POST.get('username', 'Guest')
#         query = request.POST.get('query')

#         # Fetch the last 10 messages for the current user
#         messages = Chatbot.objects.filter(username=username).order_by('-timestamp')[:10]

#         # Reorder the messages to show the latest ones first
#         messages = list(messages)
#         messages.reverse()

#         # plainText = removeHtmlTags("here put this messages.response")
#         # messages_list = list(messages.values('query', 'response'))
#         # messages_json = json.dumps(messages_list)

#         messages_json = getCleanMessages(messages)

#         # ProductItem = Product.objects.filter(visiblity="*").order_by('-timestamp')[:20]
#         ProductItem = Product.objects.order_by('-timestamp')[:20]

#         # ProductItem = Product.objects.filter(Q(visibility="*") | Q(visibility="visible")).order_by('-timestamp')[:20]

#         ProductItem_list = list(ProductItem.values('pid', 'title', 'category', 'price'))
#         # ProductItem_list = list(ProductItem.values('pid', 'title', 'category', 'price', 'keywords'))
#             # ProductItem.values('pid', 'title', 'description', 'category', 'price', 'keywords'))
#         ProductItem_json = json.dumps(ProductItem_list)
#         print(f"ProductItem_json: {ProductItem_json}")







@login_required(login_url='user_login')
def chatbot(request):
    if request.method == "POST":
        # Retrieve the username from the form, defaulting to 'Guest' if not provided
        username = request.POST.get('username', 'Guest')
        query = request.POST.get('query')
        category = request.POST.get('category', 'clothing')  # Default is 'clothing'


        # Fetch the last 10 messages for the current user
        messages = Chatbot.objects.filter(username=username).order_by('-timestamp')[:10]

        # Reorder the messages to show the latest ones first
        messages = list(messages)
        messages.reverse()

        plainText = removeHtmlTags("here put this messages.response")
        # messages_list = list(messages.values('query', 'response'))
        # messages_json = json.dumps(messages_list)

        messages_json = getCleanMessages(messages)

        # Filter products based on selected category
        # productItems = Product.objects.filter(visiblity="*")
        productItems = Product.objects.all()
        print(f"category: {category}")
        if category == "ornaments":
            productItems = productItems.filter(category="ornaments")
        elif category == "shoes":
            productItems = productItems.filter(category="shoes")
        else:
            productItems = productItems.filter(category="clothing")

        print(f"productItems: {productItems}")
        ProductItem = productItems.order_by('-timestamp')[:20]
        ProductItem_list = list(ProductItem.values('pid', 'title', 'category', 'price', 'keywords'))
            # ProductItem.values('pid', 'title', 'description', 'category', 'price', 'keywords'))
        ProductItem_json = json.dumps(ProductItem_list)


        user_profile = Userprofile.objects.filter(
            username=request.user.username).first()
        user_profile_json = "my profile data: "
        if user_profile:
            # Convert the user profile to a dictionary
            user_profile_dict = {
                'username': user_profile.username,
                'email': user_profile.email,
                'phonenumber': user_profile.phonenumber
                # 'keywords': user_profile.keywords,
                # 'gender': user_profile.gender,
                # Add any other fields from the UserProfile model that you want to include
            }

            # Convert the dictionary to a JSON string
            user_profile_json = user_profile_json + str(json.dumps(user_profile_dict))

        # Create a prompt for the chatbot
        prompt = f"""
            Act as a MyStore AI chatbot that interacts with the user based on their preferences.
            Your goal is to provide helpful and engaging responses to the user's queries.

            - You can provide the user with a clickable link to the product page.
            - The product view button must strictly follow the specified HTML format.
            - Replace `<pid>` in the example below with the actual product ID.
            - Your responses should be engaging and occasionally ask questions, but not always.
            - If query product is not in our store then suggest similar products. Or ask some question to him
            - if query is related to dress then show only dress and if its related to ornaments/jwellery then show only ornaments/jwellery
            - dont show or add images in your response
            - respond to the user query in a way that is engaging and interesting and be specific about the product what he asked for. 

            Strictly use this HTML format for the product view button:
            <a href="/product/<pid>/" target="_blank" class="text-blue-500 hover:underline bg-blue-200">View Product</a>

            Context for response:
            - User profile: {user_profile_json}
            - Product details: {ProductItem_json}
            - Chat history: {messages_json}
            - User Query: {query}

            keep bg-gray-600, text-gray-300 

            Give me a response in HTML format only, use tailwind css for stlying the html view
            """

        # prompt = remove_html_tags(prompt)
        prompt = re.sub(
            r'\n+', '\n',
            prompt).strip()  # Replaces multiple newlines with a single newline
        prompt = re.sub(r'\s+', ' ', prompt).strip()

        # print(f"prompt: {prompt}")

        try:
            response = str(gptAI(prompt))
            response = response.replace("```html", "")
            response = response.replace("```", "")
            response = re.sub(r'\n+', '\n', response).strip()
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "quota" in error_str.lower() or "ResourceExhausted" in error_str:
                response = (
                    '<div class="p-3 rounded bg-red-900 text-red-200">'
                    '<strong>⚠️ AI quota exceeded.</strong> The Gemini API free-tier daily limit has been reached. '
                    'Please try again tomorrow or upgrade your Google AI API plan at '
                    '<a href="https://ai.google.dev" target="_blank" class="underline text-red-300">ai.google.dev</a>.'
                    '</div>'
                )
            else:
                response = (
                    f'<div class="p-3 rounded bg-red-900 text-red-200">'
                    f'<strong>⚠️ AI error:</strong> {error_str[:200]}'
                    f'</div>'
                )

        Chatbot.objects.create(username=username, query=query, response=response)

        return redirect("chatbot")

    # For GET request, show chat history for the logged-in user
    username = request.user.username if request.user.is_authenticated else "Guest"
    messages = Chatbot.objects.filter(username=username).order_by('-timestamp')[:10]

    # Reorder the messages to show the latest ones first
    messages = list(messages)
    messages.reverse()

    return render(request, 'mystoreapp/chatbot.html', {
        'messages': messages,
        'username': username
    })

@login_required(login_url='user_login')
def mygallery(request):
    """Render the gallery page and show all images"""
    images = Userimages.objects.all()
    return render(request, 'mystoreapp/mygallery.html', {'images': images})

def dashboard(request):
    """
    Fetch products and display them in sections:
    - Newly added products: Sorted by timestamp
    - Trending products: Sorted by click count
    - Most bought products: Based on payment transactions
    """

    newProducts = Product.objects.order_by('-timestamp')[:4]  # Latest 8 products
    trendingProducts = Product.objects.order_by('-clickcount')[:4]  # Top 8 by clicks

    # Fetch most bought products by counting transactions
    mostBoughtProducts = (
        Product.objects.annotate(buyCount=Count('payment'))
        .order_by('-buyCount')[:4]  # Top 8 by purchase count
    )

    context = {
        "newProducts": newProducts,
        "trendingProducts": trendingProducts,
        "mostBoughtProducts": mostBoughtProducts
    }
    return render(request, "mystoreapp/dashboard.html", context)

@login_required(login_url='user_login')
def delete_image(request, image_id):
    """Handle image deletion from the database"""
    try:
        image = Userimages.objects.get(uimgid=image_id)
        image.delete()  # Delete the image record from the database
        return redirect(
            'mygallery')  # Redirect to the gallery page after deletion
    except Userimages.DoesNotExist:
        return JsonResponse({"error": "Image not found"}, status=404)

@login_required(login_url='user_login')
def upload_image(request):
    """Handle image upload from file"""
    if request.method == 'POST':
        if 'uploaded_image' in request.FILES:
            image = request.FILES['uploaded_image']
            base64_image = convert_image_to_base64(image)
            base64_image = "data:image/jpeg;base64," + base64_image
            description = "*"

            # Save to the database
            Userimages.objects.create(base64img=base64_image,
                                      description=description)
            return redirect('mygallery')

    return render(request, 'mystoreapp/upload_image.html')

@login_required(login_url='user_login')
def capture_image(request):
    """Handle image capture from webcam"""
    if request.method == 'POST':
        if 'webcam_image' in request.POST:
            base64_image = request.POST['webcam_image']
            description = "*"

            # Save to the database
            Userimages.objects.create(base64img=base64_image,
                                      description=description)
            return redirect('mygallery')

    return render(request, 'mystoreapp/capture_image.html')


# Function to convert image to base64
def convert_image_to_base64(image):
    """Converts an image file to base64."""
    image_data = BytesIO(image.read())
    encoded_image = base64.b64encode(image_data.getvalue()).decode('utf-8')
    return encoded_image

@login_required(login_url='user_login')
def profile(request):
    user_profile = Userprofile.objects.filter(
        username=request.user.username).first()

    if not user_profile:
        return redirect('user_login')

    transactions = Payment.objects.filter(
        user=user_profile).order_by('-created_at')

    if request.method == "POST":
        username = request.POST.get('username')
        biotext = request.POST.get('bio')
        email = request.POST.get('email')
        phonenumber = request.POST.get('phonenumber')
        profile_image = request.FILES.get('profile_image')

        if profile_image:
            profile_image_base64 = convert_image_to_base64(profile_image)
        else:
            profile_image_base64 = user_profile.profilepic

        user_profile.username = username
        user_profile.biotext = biotext
        user_profile.email = email
        user_profile.phonenumber = phonenumber
        user_profile.profilepic = profile_image_base64
        user_profile.save()

        return redirect('profile')

    context = {'Userprofiledata': user_profile, 'transactions': transactions}
    return render(request, 'mystoreapp/profile.html', context)


# ------------------------------------------
# Product
# ------------------------------------------


def get_image_description(image_base64: str) -> str:
    model = genai.GenerativeModel(model_name="gemini-2.0-flash")
    prompt = "Caption this image."
    response = model.generate_content([
        {
            "mime_type": "image/jpeg",
            "data": image_base64,
        },
        prompt,
    ])
    return response.text


def gptAI(prompt):
    """Try multiple Gemini models in order, falling back if quota is exhausted."""
    models_to_try = [
        "gemini-2.0-flash",
        "gemini-2.0-flash-lite",
    ]
    last_error = None
    for model_name in models_to_try:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            last_error = e
            print(f"[gptAI] Model '{model_name}' failed: {e}")
            continue
    raise last_error

    # # Example usage:
    # # Assuming you have the base64 image data already
    # with open("/content/Girls Picot Trimmed Ribbed Top.jpg", "rb") as image_file:
    #     image_data = base64.b64encode(image_file.read()).decode("utf-8")

    # # Get the description
    # description = get_image_description(image_data)
    # print(description)


# def product_detail(request, pid):
#     product = get_object_or_404(Product, pid=pid)
#     return render(request, 'mystoreapp/product_detail.html',
#                   {'product': product})

@login_required(login_url='user_login')
def product_detail(request, pid):
    product = get_object_or_404(Product, pid=pid)

    # Increment the click count
    product.clickcount += 1
    product.save(update_fields=['clickcount'])  # Save only the clickcount field

    return render(request, 'mystoreapp/product_detail.html', {'product': product})

# Clothing Products View
@login_required(login_url='user_login')
def clothing(request):
    products = Product.objects.filter(category='clothing')
    return render(request, 'mystoreapp/product.html', {'products': products})


# Ornaments Products View
@login_required(login_url='user_login')
def ornaments(request):
    products = Product.objects.filter(category='ornaments')
    return render(request, 'mystoreapp/product.html', {'products': products})


# shoes Products View
@login_required(login_url='user_login')
def shoes(request):
    products = Product.objects.filter(category='shoes')
    return render(request, 'mystoreapp/product.html', {'products': products})


# def trending(request):
#     return render(request, 'mystoreapp/trending.html')

@login_required(login_url='user_login')
def trending(request):
    trending_products = Product.objects.order_by('-clickcount')[:10]  # Get top 10 trending products
    return render(request, 'mystoreapp/product.html', {'products': trending_products, 'pagetitle': "Trending Products"})



def airecommendations(request):
    return render(request, 'mystoreapp/profile.html')


def user_register(request):
    if request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        phonenumber = request.POST['number']

        # Check if the username is unique
        if not User.objects.filter(username=username).exists():
            # Create a new user
            user = User.objects.create_user(username=username,
                                            password=password,
                                            email=email)

            Userprofile_data = Userprofile(username=username,
                                           email=email,
                                           phonenumber=phonenumber)
            Userprofile_data.save()
            return redirect('user_login')  # Redirect to your login view
        else:
            error_message = 'Username already exists'
    else:
        error_message = None

    return render(request, 'mystoreapp/mysignup.html',
                  {'error_message': error_message})


def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')  # Redirect to your dashboard view
        else:
            error_message = 'Invalid username or password'
    else:
        error_message = None

    return render(request, 'mystoreapp/mylogin.html',
                  {'error_message': error_message})


def user_logout(request):
    logout(request)
    return redirect('user_login')  # Redirect to your login view

