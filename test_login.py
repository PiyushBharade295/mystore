import requests

session = requests.Session()
login_url = "http://127.0.0.1:8000/user_login/"

response = session.get(login_url)
csrf_token = session.cookies.get('csrftoken')

login_data = {
    'csrfmiddlewaretoken': csrf_token,
    'username': 'mystoreAdmin',
    'password': '@mystore123',
    'next': '/'
}
session.post(login_url, data=login_data)

urls = [
    '/',
    '/chatbot/',
    '/clothing/',
    '/ornaments/',
    '/shoes/',
    '/trending/',
    '/mygallery/',
    '/upload_image/',
    '/capture_image/',
    '/contact/',
    '/feedback/',
    '/profile/',
    '/adminhome/',
    '/adminorders/',
    '/adminfeedback/',
    '/admintrends/',
    '/adminproductlist/',
    '/adminuploadproduct/',
]

for u in urls:
    full_url = f"http://127.0.0.1:8000{u}"
    res = session.get(full_url, allow_redirects=False)
    print(f"[{res.status_code}] {u} -> {res.headers.get('Location', '')}")
