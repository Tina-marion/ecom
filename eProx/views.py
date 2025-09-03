from django.shortcuts import render,redirect,get_object_or_404,HttpResponseRedirect
from .models import *
from order.models import *
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User,Group
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.urls import reverse
from.forms import *
from django.http import JsonResponse
import json
from .decorators import allowed_users
from django.http import HttpResponse,HttpResponseNotAllowed,HttpResponseNotFound
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.decorators.http import require_POST

from cart.forms import *
from order.views import  make_order


#This is the view for the home page.
def home(request):
    products = Product.objects.all()#This is a query expression in  that retrieves all the objects from the Product table in the database.
    context ={'products':products,}
    return render(request, 'drobe/homepage.html',context)


#This is a view for the product page which shows all products available in the database.
#@allowed_users(allowed_roles=['Customer','Admin'])
def product(request):
    cart_product_form = CartAddProductForm()
    products = Product.objects.all()  #This is a query expression in  that retrieves all the objects from the Product table in the database.
    context ={'products':products,'order':order,'cart_product_form':cart_product_form}
    return render(request,'drobe/product.html',context)



#Each product is assigned a product card for organisation and easy viewing .
def productcard(request,pk):
    cart_product_form = CartAddProductForm()
    product= Product.objects.get(id=pk) 
    context = {'cart_product_form':cart_product_form,'product':product, }
    #This retrieves a specific instance of the Product model from the database based on its primary key used as a product id.
    return render(request,'drobe/productcard.html',context)

def orderstatus(request):
    if request.user.is_authenticated:
        # Get orders for the logged-in user
        orders = Order.objects.filter(customer__user=request.user)

        context = {'orders': orders, 'user': request.user}
        return render(request, 'drobe/orderstatus.html', context)
    else:
        # Redirect to the login page or display an error message
        return redirect('login')
    


#@allowed_users(allowed_roles=['Customer','Admin'])
def category(request,foo):
    #just replacing hyphens with spaces...nothing much
    foo = foo.replace('-',' ')
    try:
        category=Category.objects.get(name=foo)
        products= Product.objects.filter(category=category)
        return render(request,'drobe/category.html',{'products':products, 'category':category})
    except:
        return redirect('home')


# This is for product registration.
@login_required(login_url= "login")
@allowed_users(allowed_roles=['Business','Admin'])
def regproduct(request):
    form = Productform()
    current_user=request.user
    user_business=Business.objects.get(user=current_user)

    if request.method == "POST":
        form= Productform(request.POST,request.FILES)
        if form.is_valid():#the product information is only saved in the database if it is valid as per the product model.
            form.instance.business=user_business
            form.save()
            return redirect ('manage')# once the product information is valid and saved in the database,the user is re-directed 
          
        else:
            return render(request,'drobe/productreg.html',{'form':form})
    else:           
        return render(request,'drobe/productreg.html',{'form':form})
    
# The regbusiness view is for registering new businesses.
#@allowed_users(allowed_roles=['Business','Admin'])
def regbusiness(request):
    form = Businessform()
    user = request.user
    if request.method =="POST":
        form= Businessform(request.POST,request.FILES)
        if form.is_valid(): #The business information must be valid for it to be saved in the database
            form.instance.user = user
            form.save()
            return redirect ('business')
        else:
            return render(request,'drobe/regbusiness.html',{'form':form})
    else:           
        return render(request,'drobe/regbusiness.html',{'form':form}) 



# This is the search view
#@allowed_users(allowed_roles=['Customer','Admin'])
def search(request):
    if request.method == 'POST':
        searched = request.POST.get('searched')
        searched_products = Product.objects.filter(name__icontains=searched)
        return render(request, 'drobe/search.html', {'searched': searched_products})
    else:
        return render(request, 'drobe/search.html', {})
      

    
#This logs the current user.
@login_required
def place_order(request):
    return make_order(request)  
    
# this adds items to the cart
# @allowed_users(allowed_roles=['Customer','Admin'])
def product_detail(request, id, slug):
    product = get_object_or_404(Product, id=id, slug=slug, available=True)
    cart_product_form = CartAddProductForm()
    context = {'product': product, 'cart_product_form': cart_product_form}
    return render(request, 'drobe/product.html', context)



# The register view is for signing up new users.
def register(request):
    form = SignUpForm()  # Instantiate a SignUpForm object

    if request.method == "POST":  # Check if the request method is POST (i.e., form submission)
        form = SignUpForm(request.POST)  # Bind POST data to the SignUpForm instance

        if form.is_valid():  # Check if the form data is valid
            new_user = form.save()  # Save the user data to the database

            # Create a Customer object associated with the new user
            Customer.objects.create(
                user=new_user,
                name=new_user.username,
                email=new_user.email,
            )

            # Add the new user to the 'Customer' group
            group = Group.objects.get(name='Customer')
            new_user.groups.add(group)

            # Extract username and password from the form data
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password1')

            # Authenticate the user
            user = authenticate(request, username=username, password=password)

            if user is not None:  # Check if user authentication is successful
                login(request, user)  # Log in the user
                return redirect('home')  # Redirect to the home page
        else:
            return redirect('home')  # Redirect to the home page if form data is invalid
    else:
        return render(request, 'drobe/signup.html', {'form': form})  # Render the signup form template

    


def register_bss(request):
    form = BssRegForm()
    if request.method =="POST":
        form= SignUpForm(request.POST)
        if form.is_valid(): #The business information must be valid for it to be saved in the database
            new_business=form.save()

            group = Group.objects.get(name='Business')
            new_business.groups.add(group)
     
            username= form.cleaned_data.get('username')   #This extracts the cleaned and validated value of the 'username' field from the form
            password= form.cleaned_data.get('password1')  #This extracts the cleaned and validated value of the 'password1' field from the form
            user = authenticate(request,username=username,password=password)
            if user is not None: #once the user is fully registered and saved in the database, they are now authenticated and logged in
                login(request,user)
                return redirect ('regbusiness')
        else: 
            return redirect ('regbusiness')
    else:           
        return render(request,'drobe/bssreg.html',{'form':form})    
        


def order(request, status=None):
    if request.user.is_authenticated:
        customer = request.user.customer
        if status:
            orders = Order.objects.filter(customer=customer, status = status)
        else:
            orders = Order.objects.filter(customer = customer)



        
def business_update_products(request, id):
    product = get_object_or_404(Product, id=id)

    if request.method == 'POST':
        form = Productform(request.POST, instance=product)
        if form.is_valid():
            form.save()
            return redirect('business_products')  # Redirect to product list view after editing
    else:
        form = Productform(instance=product)

    return render(request, 'drobe/business_update_products.html', {'form': form})



@allowed_users(allowed_roles=['Customer','Admin'])
def customer_info(request):

    if request.user.is_authenticated:
        user = request.user
        customer = Customer.objects.get(user=user)
        orders = Order.objects.filter(customer__user=user)
        return render(request, 'drobe/userprofile.html', {'customer': customer, 'orders': orders})
    else:
        return render(request, 'drobe/homepage.html')





@allowed_users(allowed_roles=['Business', 'Admin'])
def manage(request):
    try:
        # Try to retrieve the Business object associated with the current user
        business = get_object_or_404(Business, user=request.user)
        
        # Retrieve products associated with the business
        products = Product.objects.filter(business=business)
        
        # Retrieve orders associated with customers of the business
        orders = Order.objects.filter(customer__business__user=request.user)
        
       # Filter ordered items related to the user's business
        items = OrderedProducts.objects.filter(product__in=products)

        # Render the manage.html template with the retrieved data
        return render(request, 'drobe/manage.html', {
            'products': products,
            'orders': orders,
            'items': items
        })
    
    # Handle the case where the Business object does not exist for the current user
    except Business.DoesNotExist:
        return HttpResponse("Business not found.")
    
    # Handle the case where no orders are found for the current user's business
    except Order.DoesNotExist:
        return HttpResponse("No orders found.")
    
    # Handle any other exceptions that might occur
    except Exception as e:
        return HttpResponse(f"An error occurred: {e}")
    
    


@login_required
@allowed_users(allowed_roles=['Business','Admin'])
def edit_business(request):
    business = request.user.business

    if request.method == 'POST':
          # If it is a POST request, instantiate a BusinessEditForm object with POST data and the instance of the business object
        form = BusinessEditForm(request.POST, instance=business)
        if form.is_valid():
            # Assign the current user to the user field
            business.user = request.user
            form.save()
            return redirect('business')
    else:
        form = BusinessEditForm(instance=business)
    return render(request, 'drobe/edit_business.html', {'form': form})


@require_POST
def update_order_status(request, order_id):
    # Retrieve the order object with the given order_id from the Checkout model
    order = get_object_or_404(Checkout, id=order_id)
    
    # Update the status of the retrieved order to 'Delivered'
    order.status = 'Delivered'
    
    # Save the updated order object to the database
    order.save()
    
    # Redirect the user to the 'manage' page after updating the order status
    return redirect('manage')
  


@allowed_users(allowed_roles=['Business','Admin'])
def delete_product(request, product_id):
    if request.method == 'POST':
        try:
            product = Product.objects.get(pk=product_id)
            product.delete()
            return redirect('manage')  # Redirect to a view that displays the list of products
        except Product.DoesNotExist:
            return HttpResponseNotFound('Product not found')
    else:
        return HttpResponseNotAllowed(['POST'])  # Allow only POST requests
    

@allowed_users(allowed_roles=['Business','Admin'])
def delete_order(request, order_id):
    if request.method == 'POST':
        order = Checkout.objects.filter(id=order_id).first()
        if order:
            order.delete()
            messages.success(request, 'Order deleted successfully.')
        else:
            messages.error(request, 'Order does not exist.')
    else:
        messages.error(request, 'Invalid request method.')

    return redirect('manage')  


def orderstatus(request):
    if request.user.is_authenticated:
        # Get orders for the logged-in user
        orders = Checkout.objects.filter(customer__user=request.user)

        context = {'orders': orders, 'user': request.user}
        return render(request, 'drobe/orderstatus.html', context)
    else:
        # Redirect to the login page or display an error message
        return redirect(request, 'drobe/login.html')
    
 

class CustomLoginView(LoginView):
    def get_success_url(self):
        user = self.request.user
        if user.groups.filter(name='Customer').exists():
            return redirect('home')  # Static URL path
        elif user.groups.filter(name='Business').exists():
            return redirect('business')  # Static URL path
        else:
            return redirect('home')  # Static URL path


class CustomLogoutView(LogoutView):
    next_page = '/home'


@allowed_users(allowed_roles=['Business','Admin'])
def business(request):
    user = request.user
    
    # Retrieve the business object related to the current user
    business = Business.objects.get(user=user)
    return render(request, 'drobe/business1.html', {'business_profile': business})