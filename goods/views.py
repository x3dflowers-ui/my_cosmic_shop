from django.shortcuts import render, redirect
from django.http import JsonResponse
from .models import Product  # добавь эту строчку в начало файла, если её нет

def product_list(request):
    products = Product.objects.all()
    return render(request, 'goods/product_list.html', {'products': products})

def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    
    # Получаем товар из базы данных
    try:
        product = Product.objects.get(id=product_id)
    except Product.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Товар не найден'}, status=404)
    
    # Добавляем или обновляем товар в корзине
    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += 1
    else:
        cart[str(product_id)] = {
            'name': product.name,
            'price': product.price,
            'quantity': 1,
        }
    
    request.session['cart'] = cart
    cart_count = sum(item['quantity'] for item in cart.values())
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'cart_count': cart_count})
    
    return redirect('product_list')

def cart_view(request):
    cart = request.session.get('cart', {})
    cart_items = []
    total = 0
    
    for product_id, item in cart.items():
        item_total = item['price'] * item['quantity']
        total += item_total
        cart_items.append({
            'id': product_id,
            'name': item['name'],
            'price': item['price'],
            'quantity': item['quantity'],
            'total': item_total,
        })
    
    return render(request, 'goods/cart.html', {
        'cart_items': cart_items,
        'total': total,
        
    })
def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    
    # Удаляем товар из корзины
    if str(product_id) in cart:
        del cart[str(product_id)]
    
    # Сохраняем обновлённую корзину
    request.session['cart'] = cart
    
    # Перенаправляем обратно на страницу корзины
    return redirect('cart')
