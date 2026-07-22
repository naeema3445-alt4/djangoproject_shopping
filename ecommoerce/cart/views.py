from django.shortcuts import render
from shop.models import Product
from cart.models import Cart,Order,Account
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
@login_required
def cart_view(request):   #for displaying cart for current user
    u=request.user
    total=0
    c=Cart.objects.filter(user=u)   #each items we add to card
    for i in c:
        total=total+i.quantity*i.product.price  #to find the total amount


    return render(request,'cart.html',{'c':c,'total':total})

@login_required

def addtocart(request,p):  #for adding a particular product to cart
    p=Product.objects.get(id=p)         #that id is passed from detail page and added into p
    u=request.user                       #here we get that curently login user into u
    try:
        cart=Cart.objects.get(user=u,product=p)
        if(p.stock>0):
          cart.quantity += 1
          cart.save()
          p.stock -= 1
          p.save()

    except:
        if (p.stock > 0):

            cart=Cart.objects.create(product=p,user=u,quantity=1)
            cart.save()
            p.stock -= 1
            p.save()

    return cart_view(request) #cart pagilk call povum and display vera cart htmlilk

def cart_remove(request,p):
    p = Product.objects.get(id=p)
    u = request.user
    try:
        cart = Cart.objects.get(user=u, product=p)
        if (cart.quantity > 1):
            cart.quantity -= 1
            cart.save()
            p.stock += 1
            p.save()

        else:
            cart.delete()
            p.stock += 1
            p.save()

    except:
        pass
    return cart_view(request)


def full_remove(request,p):
    p = Product.objects.get(id=p)
    u = request.user
    try:
        cart = Cart.objects.get(user=u, product=p)
        cart.delete()
        p.stock+= cart.quantity
        p.save()
    except:
        pass
    return cart_view(request)
@login_required
def orderform(request):
    if(request.method=="POST"):
        a=request.POST['a']
        p=request.POST['p']
        n=request.POST['n']


        u=request.user    #to know the current
        c=Cart.objects.filter(user=u)

        total=0
        for i in c:
            total=total+i.quantity*i.product.price


        try:
            ac=Account.objects.get(accnt_num=n)
            if(ac.amount >= total):    #accuntile amount greater or equal than cart total then amount should e debited otherwise not
                ac.amount=ac.amount-total
                ac.save()
                # return HttpResponse(ac.amount)
                for i in c:
                    o=Order.objects.create(user=u,product=i.product,address=a,phone=p,no_of_items=i.quantity,order_status="paid")
                    o.save()
                c.delete()    #after deducting amount and adding data to order table cart need to be cleared


                msg="Order Placed Successfully"
                print(msg)
                return render(request,'orderdetail.html',{'message':msg})
            else:
                # return HttpResponse("Insufficient")
                msg = "Insufficient amount.You can't place the order"
                print(msg)
                return render(request, 'orderdetail.html', {'message': msg})
        except:
            pass

    return render(request,'orderform.html')


@login_required
def orderview(request):
    u=request.user
    o=Order.objects.filter(user=u)
    return render(request,'orderview.html',{'o':o,'u':u.username})