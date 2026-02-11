from django.core.management.base import BaseCommand
from api.models import Product


class Command(BaseCommand):
    help = 'Load sample products into the database'

    def handle(self, *args, **options):
        products_data = [
            {
                'name': 'iPhone 15 Pro',
                'description': 'Apple iPhone 15 Pro with advanced camera and A17 Pro chip',
                'price_cents': 99999,
                'image': 'https://via.placeholder.com/400x400?text=iPhone+15+Pro',
                'count_in_stock': 50,
                'category': 'Electronics',
                'rating': 4.8,
            },
            {
                'name': 'MacBook Pro',
                'description': '14-inch MacBook Pro with M3 Pro chip',
                'price_cents': 199999,
                'image': 'https://via.placeholder.com/400x400?text=MacBook+Pro',
                'count_in_stock': 30,
                'category': 'Electronics',
                'rating': 4.9,
            },
            {
                'name': 'Samsung Galaxy S24',
                'description': 'Premium Android smartphone with excellent camera',
                'price_cents': 89999,
                'image': 'https://via.placeholder.com/400x400?text=Galaxy+S24',
                'count_in_stock': 45,
                'category': 'Electronics',
                'rating': 4.6,
            },
            {
                'name': 'Sony WH-1000XM5',
                'description': 'Premium noise-canceling wireless headphones',
                'price_cents': 39999,
                'image': 'https://via.placeholder.com/400x400?text=Sony+Headphones',
                'count_in_stock': 100,
                'category': 'Audio',
                'rating': 4.7,
            },
            {
                'name': 'iPad Air',
                'description': 'Versatile tablet with M1 chip and beautiful display',
                'price_cents': 59999,
                'image': 'https://via.placeholder.com/400x400?text=iPad+Air',
                'count_in_stock': 40,
                'category': 'Electronics',
                'rating': 4.5,
            },
            {
                'name': 'Apple Watch Series 9',
                'description': 'Advanced smartwatch with health and fitness features',
                'price_cents': 39999,
                'image': 'https://via.placeholder.com/400x400?text=Apple+Watch',
                'count_in_stock': 60,
                'category': 'Wearables',
                'rating': 4.6,
            },
            {
                'name': 'DJI Air 3S',
                'description': 'Professional drone with 4K camera and 46-minute flight time',
                'price_cents': 75999,
                'image': 'https://via.placeholder.com/400x400?text=DJI+Drone',
                'count_in_stock': 20,
                'category': 'Drones',
                'rating': 4.8,
            },
            {
                'name': 'Canon EOS R5',
                'description': 'Professional mirrorless camera for photography and videography',
                'price_cents': 398000,
                'image': 'https://via.placeholder.com/400x400?text=Canon+Camera',
                'count_in_stock': 15,
                'category': 'Cameras',
                'rating': 4.9,
            },
            {
                'name': 'LG OLED TV 55"',
                'description': '55-inch 4K OLED TV with stunning picture quality',
                'price_cents': 199999,
                'image': 'https://via.placeholder.com/400x400?text=LG+OLED+TV',
                'count_in_stock': 25,
                'category': 'Electronics',
                'rating': 4.7,
            },
            {
                'name': 'SteelSeries Apex Pro',
                'description': 'Premium gaming keyboard with adjustable switches',
                'price_cents': 19999,
                'image': 'https://via.placeholder.com/400x400?text=Gaming+Keyboard',
                'count_in_stock': 80,
                'category': 'Gaming',
                'rating': 4.5,
            },
        ]

        created_count = 0
        for product_data in products_data:
            product, created = Product.objects.get_or_create(
                name=product_data['name'],
                defaults=product_data
            )
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Created: {product.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'⊘ Already exists: {product.name}')
                )

        self.stdout.write(
            self.style.SUCCESS(f'\n✓ Successfully loaded {created_count} products!')
        )
