from data.models import Model, Product

def show_all_products():
    db_Model = Model()
    session = db_Model.Session()
    
    try:
        # Получаем все товары
        products = session.query(Product).all()
        
        print(f"\n{'='*80}")
        print(f"📦 ВСЕ ТОВАРЫ В БАЗЕ (всего: {len(products)})")
        print(f"{'='*80}")
        
        for product in products:
            print(f"ID: {product.id}")
            print(f"Название: {product.name}")
            print(f"Цена до скидки: {product.price} ₽")
            print(f"Цена со скидкой: {product.disc_price} ₽")
            print(f"Рейтинг: {product.rating}")
            print(f"Отзывы: {product.reviews}")
            print(f"Маркетплейс: {product.marketplace}")
            print(f"Дата доставки: {product.delivery_date}")
            print(f"Дата сбора: {product.collection_date}")
            print(f"Ссылка: {product.link}")
            print(f"{'-'*80}")
            
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        session.close()

# Вызов
show_all_products()