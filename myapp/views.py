from django.shortcuts import render, redirect
from .models import User, Product, Wishlist, Cart
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
import json
from django.core.mail import send_mail
from django.conf import settings
import stripe
import random

stripe.api_key = settings.STRIPE_SECRET_KEY
YOUR_DOMAIN = 'http://localhost:8000'

def index(request):
    products = Product.objects.all()
    try:
        user = User.objects.get(email=request.session['email'])
        if user.user_type == 'buyer':
            return render(request, 'index.html', {'products': products})
        else:
            products = Product.objects.filter(seller=User.objects.get(email=request.session['email']))
            return render(request, 'seller_index.html', {'products': products})
    except:
        return render(request, 'index.html', {'products': products})

def about(request):
    return render(request, 'about.html')

def contact(request):
    return render(request, 'contact.html')

def shop(request):
    products = Product.objects.all()
    return render(request, 'shop.html', {'products': products})

def shop_category(request, category):
    if category == 'featured':
        products = Product.objects.all()
    elif category == 'price_high_to_low':
        products = Product.objects.all()
    elif category == 'price_low_to_high':
        products = Product.objects.all()
    else:
        products = Product.objects.filter(product_category=category)
    return render(request, 'shop_category.html', {'products': products})

def news(request):
    return render(request, 'news.html')

def login(request):
    if request.method == 'POST':
        try:
            user = User.objects.get(email=request.POST['email'])
            if request.POST['password'] == user.password:
                request.session['email'] = user.email
                request.session['profile_picture'] = user.profile_picture.url

                msg = "Logged in successfully"
                if user.user_type == 'buyer':
                    products = Product.objects.all()
                    try:
                        wishlists = Wishlist.objects.filter(user=user)
                        request.session['wishlist_count'] = len(wishlists)
                    except:
                        request.session['wishlist_count'] = 0
                    try:
                        carts = Cart.objects.filter(user=user, payment_status=False)
                        request.session['cart_count'] = len(carts)
                    except:
                        request.session['cart_count'] = 0
                    return render(request, 'index.html', {'msg': msg, 'products': products})
                else:
                    products = Product.objects.filter(seller=User.objects.get(email=request.session['email']))
                    return render(request, 'seller_index.html', {'msg': msg, 'products': products})
            else:
                msg = "Incorrect Password"
        except:
            msg = "Incorrect Email"
        return render(request, 'login.html', {'msg': msg})
    return render(request, 'login.html')

def signup(request):
    if request.method == 'POST':
        try:
            user = User.objects.get(email=request.POST['email'])
            msg = "Email already Registered"
        except:
            if request.POST['password'] == request.POST['cpassword']:
                try:
                    User.objects.create(
                        fname = request.POST['fname'],
                        lname = request.POST['lname'],
                        mobile = request.POST['mobile'],
                        email = request.POST['email'],
                        password = request.POST['password'],
                        profile_picture = request.FILES['profile_picture'],
                        user_type = request.POST['user_type']
                    )
                    user = User.objects.get(email=request.POST['email'])
                    request.session['email'] = user.email
                    request.session['profile_picture'] = user.profile_picture.url

                    msg = "Signed up successfully"
                    if user.user_type == 'buyer':
                        products = Product.objects.all()
                        return render(request, 'index.html', {'msg': msg, 'products': products})
                    else:
                        return render(request, 'seller_index.html', {'msg': msg})
                except:
                    msg = "All Fields are mendatory"
                    return render(request, 'signup.html', {'msg': msg})
            else:
                msg = "Password and Confirm Password don't match"
        return render(request, 'signup.html', {'msg': msg})
    return render(request, 'signup.html')

def forgot_password(request):
    if request.method == 'POST':
        try:
            user = User.objects.get(email=request.POST['email'])
            otp = random.randint(1000, 9999)
            request.session['otp'] = otp
            request.session['email'] = user.email
            address = user.email
            subject = 'Sending OTP'
            message = 'Your OTP for forgot password is '+str(otp)+'.'
            try:
                send_mail(subject, message, settings.EMAIL_HOST_USER, [address,])
                return render(request, 'verify_otp.html')
            except Exception as e:
                msg = e
                return render(request, 'forgot_password.html', {'msg': msg})
        except:
            msg = "Incorrect Email"
            return render(request, 'forgot_password.html', {'msg': msg})
    return render(request, 'forgot_password.html')

def verify_otp(request):
    if request.method == 'POST':
        if int(request.POST['otp']) == int(request.session['otp']):
            del request.session['otp']
            return render(request, 'create_new_password.html')
        else:
            msg = "Incorrect OTP"
            return render(request, 'verify_otp.html', {'msg': msg})

def create_new_password(request):
    if request.method == 'POST':
        if request.POST['new_password'] == request.POST['cnew_password']:
            user = User.objects.get(email=request.session['email'])
            user.password = request.POST['new_password']
            user.save()
            request.session['profile_picture'] = user.profile_picture.url
            msg = "Logged in successfully"
            if user.user_type == 'buyer':
                products = Product.objects.all()
                try:
                    wishlists = Wishlist.objects.filter(user=user)
                    request.session['wishlist_count'] = len(wishlists)
                except:
                    request.session['wishlist_count'] = 0
                try:
                    carts = Cart.objects.filter(user=user, payment_status=False)
                    request.session['cart_count'] = len(carts)
                except:
                    request.session['cart_count'] = 0
                return render(request, 'index.html', {'msg': msg, 'products': products})
            else:
                products = Product.objects.filter(seller=User.objects.get(email=request.session['email']))
                return render(request, 'seller_index.html', {'msg': msg, 'products': products})
        else:
            msg = "New Password and Confirm New Password don't match"
            return render(request, 'create_new_password.html', {'msg': msg})

def logout(request):
    try:
        del request.session['email']
        del request.session['profile_picture']
        msg = "Logged out successfully"
    except:
        msg = "Logged out successfully"
    products = Product.objects.all()
    return render(request, 'index.html', {'msg': msg, 'products': products})

def edit_profile(request):
    user = User.objects.get(email=request.session['email'])
    if request.method == 'POST':
        user.fname = request.POST['fname']
        user.lname = request.POST['lname']
        user.mobile = request.POST['mobile']
        user.user_type = request.POST['user_type']
        try:
            user.profile_picture = request.FILES['profile_picture']
        except:
            pass
        user.save()
        request.session['profile_picture'] = user.profile_picture.url
        msg = "Profile Updated successfully"

        if user.user_type == 'buyer':
            products = Product.objects.all()
            return render(request, 'index.html', {'msg': msg, 'products': products})
        else:
            products = Product.objects.filter(seller=User.objects.get(email=request.session['email']))
            return render(request, 'seller_index.html', {'msg': msg, 'products': products})
    if user.user_type == 'buyer':
        return render(request, 'edit_profile.html', {'user': user})
    else:
        return render(request, 'seller_edit_profile.html', {'user': user})

def seller_add_product(request):
    if request.method == 'POST':
        seller = User.objects.get(email=request.session['email'])
        try:
            Product.objects.create(
                seller = seller,
                product_category = request.POST['product_category'],
                product_name = request.POST['product_name'],
                product_price = request.POST['product_price'],
                product_desc = request.POST['product_desc'],
                product_image = request.FILES['product_image']
            )
            msg = "Product Added successfully"
            products = Product.objects.filter(seller=seller)
            return render(request, 'seller_index.html', {'msg': msg, 'products': products})
        except:
            msg = "All Fields are mendatory"
            return render(request, 'seller_add_product.html', {'msg': msg})
    return render(request, 'seller_add_product.html')

def seller_view_product(request):
    products = Product.objects.filter(seller=User.objects.get(email=request.session['email']))
    return render(request, 'seller_view_product.html', {'products': products})

def product_details(request, pk):
    product = Product.objects.get(pk=pk)
    if 'email' not in request.session:
        msg = "Kindly Login first to view Product's details"
        return render(request, 'login.html', {'msg': msg})
    user = User.objects.get(email=request.session['email'])
    wishlist_flag = False
    cart_flag = False
    if user.user_type == 'seller':
        return render(request, 'seller_product_details.html', {'product': product})
    else:
        try:
            Wishlist.objects.get(user=user, product=product)
            wishlist_flag = True
        except:
            pass
        try:
            Cart.objects.get(user=user, product=product, payment_status=False)
            cart_flag = True
        except:
            pass
        return render(request, 'product_details.html', {'product': product, 'wishlist_flag': wishlist_flag, 'cart_flag': cart_flag})

def seller_edit_product(request, pk):
    product = Product.objects.get(pk=pk)
    if request.method == 'POST':
        product.product_name = request.POST['product_name']
        product.product_price = request.POST['product_price']
        product.product_desc = request.POST['product_desc']
        if request.POST['product_category'] != '':
            product.product_category = request.POST['product_category']
        try:
            product.product_image = request.FILES['product_image']
        except:
            pass
        product.save()
        return redirect('seller_view_product')
    return render(request, 'seller_edit_product.html', {'product': product})

def seller_delete_product(request, pk):
    product = Product.objects.get(pk=pk)
    product.delete()
    return redirect('seller_view_product')

def add_to_wishlist(request, pk):
    user = User.objects.get(email=request.session['email'])
    product = Product.objects.get(pk=pk)
    Wishlist.objects.create(user=user, product=product)
    wishlists = Wishlist.objects.filter(user=user)
    request.session['wishlist_count'] = len(wishlists)

    return redirect('view_wishlist')

def view_wishlist(request):
    user = User.objects.get(email=request.session['email'])
    wishlists = Wishlist.objects.filter(user=user)

    return render(request, 'wishlist.html', {'wishlists': wishlists})

def remove_from_wishlist(request, pk):
    user = User.objects.get(email=request.session['email'])
    product = Product.objects.get(pk=pk)
    wishlist = Wishlist.objects.get(user=user, product=product)
    wishlist.delete()
    try:
        wishlists = Wishlist.objects.filter(user=user)
        request.session['wishlist_count'] = len(wishlists)
    except:
        request.session['wishlist_count'] = 0
    return redirect('view_wishlist')

def add_to_cart(request, pk):
    user = User.objects.get(email=request.session['email'])
    product = Product.objects.get(pk=pk)
    Cart.objects.create(
        user = user,
        product = product,
        product_price = product.product_price,
        product_quantity = 1,
        product_total_price = product.product_price,
        payment_status = False
    )
    carts = Cart.objects.filter(user=user, payment_status=False)
    request.session['cart_count'] = len(carts)

    return redirect('view_cart')

def view_cart(request):
    user = User.objects.get(email=request.session['email'])
    carts = Cart.objects.filter(user=user, payment_status=False)

    total_items = 0
    net_price = 0
    for i in carts:
        total_items += i.product_quantity
        net_price += i.product_total_price

    return render(request, 'cart.html', {'carts': carts, 'total_items': total_items, 'net_price': net_price})

def remove_from_cart(request, pk):
    user = User.objects.get(email=request.session['email'])
    product = Product.objects.get(pk=pk)
    cart = Cart.objects.get(user=user, product=product)
    cart.delete()
    try:
        carts = Cart.objects.filter(user=user, payment_status=False)
        request.session['cart_count'] = len(carts)
    except:
        request.session['cart_count'] = 0
    return redirect('view_cart')

def change_quantity(request):
    cid = int(request.POST['cid'])
    cart = Cart.objects.get(id=cid)
    product_quantity = int(request.POST['product_quantity'])
    cart.product_quantity = product_quantity
    cart.product_total_price = cart.product_price * product_quantity
    cart.save()
    return redirect('view_cart')

@csrf_exempt
def create_checkout_session(request):
	amount = int(json.load(request)['post_data'])
	final_amount=amount*100
	user=User.objects.get(email=request.session['email'])
	user_name=f"{user.fname} {user.lname}"
	user_address=f"Ahmedabad"
	user_mobile=f"{user.mobile}"
	session = stripe.checkout.Session.create(
		payment_method_types=['card'],
		line_items=[{
			'price_data': {
				'currency': 'inr',
				'unit_amount': final_amount,
				'product_data': {
					'name': 'Checkout Session Data',
					'description':f'''Customer:{user_name},\n\n
					Address:Ahmedabad,\n
					Mobile:{user_mobile}''',
				},
			},
			'quantity': 1,
			}],
		mode='payment',
		success_url=YOUR_DOMAIN + '/success.html',
		cancel_url=YOUR_DOMAIN + '/cancel.html',
		customer_email=user.email,
		shipping_address_collection={
			'allowed_countries':['IN'],
		}
		)
	return JsonResponse({'id': session.id})

def success(request):
	user=User.objects.get(email=request.session['email'])
	carts=Cart.objects.filter(user=user,payment_status=False)
	for i in carts:
		i.payment_status=True
		i.save()
	carts=Cart.objects.filter(user=user,payment_status=False)
	request.session['cart_count']=len(carts)
	return render(request,'success.html')

def cancel(request):
	return render(request,'cancel.html')

def myorder(request):
    user=User.objects.get(email=request.session['email'])
    carts=Cart.objects.filter(payment_status=True,user=user)
    return render(request,'myorder.html',{'carts':carts})