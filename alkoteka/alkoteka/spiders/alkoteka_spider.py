import scrapy
import json
from datetime import datetime


class AlkotekaSpider(scrapy.Spider):
    name = 'alkoteka'
    allowed_domains = ['alkoteka.com']

    # Список категорий для парсинга
    categories = [
        'vino',
        'krepkiy-alkogol',
        'slaboalkogolnye-napitki-2',
    ]

    # Фиксированное количество страниц для парсинга
    MAX_PAGES = 7

    def start_requests(self):
        """
        Начинаем парсинг с первой категории.
        """
        self.current_category_index = 0  # Индекс текущей категории
        yield scrapy.Request(
            self.get_category_url(self.categories[self.current_category_index], page=1),
            callback=self.parse
        )

    def parse(self, response: scrapy.http.Response):
        # Преобразуем JSON-ответ в словарь Python
        data = json.loads(response.text)

        # Извлекаем категорию из URL
        try:
            category_slug = response.url.split('root_category_slug=')[1].split('&')[0]
        except IndexError:
            self.logger.error(f"Ошибка при извлечении категории из URL: {response.url}")
            return

        category_name = self.get_category_name(category_slug)
        self.logger.info(f"Processing category: {category_name}")

        # Добавляем категорию как отдельную строку
        yield {
            'category': category_name,
            'type': 'category_header'
        }

        # Извлекаем список товаров
        products = data.get('results', [])
        for product in products:
            # Извлекаем основные данные о товаре
            item = {
                'timestamp': datetime.now().isoformat(),
                'RPC': product.get('uuid'),
                'url': product.get('product_url'),
                'title': product.get('name'),
                'marketing_tags': [label['title'] for label in product.get('filter_labels', [])],
                'brand': product.get('slug', '').split('-')[0].capitalize(),
                'section': [
                    product.get('category', {}).get('parent', {}).get('name'),
                    product.get('category', {}).get('name')
                ],
                'price_data': {
                    "current": round(float(product.get('price', 0)), 2),
                    "original": round(float(product.get('prev_price', 0)), 2) if product.get('prev_price') else None,
                    "sale_tag": f"Скидка {round(((float(product.get('prev_price', 0)) - float(product.get('price', 0))) / float(product.get('prev_price', 0))) * 100, 2)} %" if product.get('prev_price') else "Скидка 0 %",
                },
                'stock': {
                    "in_stock": product.get('quantity', 0) > 0,
                    "count": product.get('quantity', 0),
                },
                'assets': {
                    "main_image": product.get('image_url'),  # Ссылка на основное изображение товара.
                    "set_images": [product.get('image_url')] if product.get('image_url') else [],  # Список ссылок на все изображения товара.
                    "view360": [],
                    "video": [],
                },
                'metadata': {
                    "uuid": product.get('uuid'),
                    "vendor_code": product.get('vendor_code'),
                    "name": product.get('name'),
                    "subname": product.get('subname'),
                    "status": product.get('status'),
                    "quantity_total": product.get('quantity_total'),
                    "color": product.get('action_labels', [{}])[0].get('color'),
                },
                'variants': len(product.get('filter_labels', [{}])[0].get('values', [])),
                'category': category_name,  # Добавляем категорию в каждый товар
            }

            yield item

        # Проверяем, есть ли следующая страница
        meta = data.get('meta', {})
        current_page = meta.get('current_page', 1)
        self.logger.info(f"Category: {category_name}, Current_page: {current_page}, Max_pages: {self.MAX_PAGES}")

        if current_page < self.MAX_PAGES:
            next_page = current_page + 1
            next_url = self.get_category_url(category_slug, page=next_page)
            self.logger.info(f"Requesting next page: {next_url}")
            yield scrapy.Request(next_url, callback=self.parse)
        else:
            # Если достигнута последняя страница текущей категории, переходим к следующей категории
            self.current_category_index += 1
            if self.current_category_index < len(self.categories):
                self.logger.info(f"Switching to next category: {self.categories[self.current_category_index]}")
                yield scrapy.Request(
                    self.get_category_url(self.categories[self.current_category_index], page=1),
                    callback=self.parse
                )

    def get_category_url(self, category_slug, page):
        """
        Формирует URL для указанной категории и страницы.
        """
        return (
            f"https://alkoteka.com/web-api/v1/product?"
            f"city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&"
            f"page={page}&per_page=20&root_category_slug={category_slug}"
        )

    def get_category_name(self, category_slug):
        """Преобразует slug категории в читаемое название."""
        category_mapping = {
            'vino': 'Вино',
            'krepkiy-alkogol': 'Крепкий алкоголь',
            'slaboalkogolnye-napitki-2': 'Слабоалкогольные напитки',
        }
        return category_mapping.get(category_slug, category_slug.capitalize())



# import scrapy
# import json
# from datetime import datetime
#
#
# class AlkotekaSpider(scrapy.Spider):
#     name = 'alkoteka'
#     allowed_domains = ['alkoteka.com']
#     start_urls = [
#         'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page=1&per_page=20&root_category_slug=vino',
#         'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page=1&per_page=20&root_category_slug=krepkiy-alkogol',
#         'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page=1&per_page=20&root_category_slug=slaboalkogolnye-napitki-2',
#     ]
#
#     # Фиксированное количество страниц для парсинга
#     MAX_PAGES = 7
#
#     def parse(self, response: scrapy.http.Response):
#         # Преобразуем JSON-ответ в словарь Python
#         data = json.loads(response.text)
#
#         # Извлекаем категорию из URL
#         try:
#             if 'root_category_slug=' not in response.url:
#                 raise ValueError("Параметр 'root_category_slug' отсутствует в URL")
#
#             category_slug = response.url.split('root_category_slug=')[1].split('&')[0]
#         except (IndexError, ValueError) as e:
#             self.logger.error(f"Ошибка при извлечении категории из URL: {response.url}. Ошибка: {e}")
#             return
#
#         category_name = self.get_category_name(category_slug)
#
#         # Добавляем категорию как отдельную строку
#         yield {
#             'category': category_name,
#             'type': 'category_header'  # Метка для обозначения строки с категорией
#         }
#
#         # Извлекаем список товаров
#         products = data.get('results', [])
#         for product in products:
#             # Извлекаем основные данные о товаре
#             item = {
#                 'timestamp': datetime.now().isoformat(),
#                 'RPC': product.get('uuid'),
#                 'url': product.get('product_url'),
#                 'title': product.get('name'),
#                 'marketing_tags': [label['title'] for label in product.get('filter_labels', [])],
#                 'brand': product.get('slug', '').split('-')[0].capitalize(),
#                 'section': [
#                     product.get('category', {}).get('parent', {}).get('name'),
#                     product.get('category', {}).get('name')
#                 ],
#                 'price_data': {
#                     "current": round(float(product.get('price', 0)), 2),
#                     "original": round(float(product.get('prev_price', 0)), 2) if product.get('prev_price') else None,
#                     "sale_tag": f"Скидка {round(((float(product.get('prev_price', 0)) - float(product.get('price', 0))) / float(product.get('prev_price', 0))) * 100, 2)} %" if product.get('prev_price') else "Скидка 0 %",
#                 },
#                 'stock': {
#                     "in_stock": product.get('quantity', 0) > 0,
#                     "count": product.get('quantity', 0),
#                 },
#                 'assets': {
#                     "main_image": product.get('image_url'),  # Ссылка на основное изображение товара.
#                     "set_images": [product.get('image_url')] if product.get('image_url') else [],  # Список ссылок на все изображения товара.
#                     "view360": [],
#                     "video": [],
#                 },
#                 'metadata': {
#                     "uuid": product.get('uuid'),
#                     "vendor_code": product.get('vendor_code'),
#                     "name": product.get('name'),
#                     "subname": product.get('subname'),
#                     "status": product.get('status'),
#                     "quantity_total": product.get('quantity_total'),
#                     "color": product.get('action_labels', [{}])[0].get('color'),
#                 },
#                 'variants': len(product.get('filter_labels', [{}])[0].get('values', [])),
#                 'category': category_name,  # Добавляем категорию в каждый товар
#             }
#
#             yield item
#
#         # Проверяем, есть ли следующая страница
#         meta = data.get('meta', {})
#         current_page = meta.get('current_page', 1)
#         self.logger.info(f"Current_page: {current_page}, Max_pages: {self.MAX_PAGES}")
#
#         if current_page < self.MAX_PAGES:
#             next_page = current_page + 1
#             next_url = response.url.split('&page=')[0] + f'&page={next_page}&per_page=20&root_category_slug={category_slug}'
#             self.logger.info(f"Requesting next page: {next_url}")
#             yield scrapy.Request(next_url, callback=self.parse)
#
#     def get_category_name(self, category_slug):
#         """Преобразует slug категории в читаемое название."""
#         category_mapping = {
#             'vino': 'Вино',
#             'krepkiy-alkogol': 'Крепкий алкоголь',
#             'slaboalkogolnye-napitki-2': 'Слабоалкогольные напитки',
#         }
#         return category_mapping.get(category_slug, category_slug.capitalize())



# import scrapy
# import json
# from datetime import datetime
#
#
# class AlkotekaSpider(scrapy.Spider):
#     name = 'alkoteka'
#     allowed_domains = ['alkoteka.com']
#     start_urls = [
#         'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page=1&per_page=20&root_category_slug=vino',
#         'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page=1&per_page=20&root_category_slug=krepkiy-alkogol',
#         'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page=1&per_page=20&root_category_slug=slaboalkogolnye-napitki-2',
#     ]
#
#     # Фиксированное количество страниц для парсинга
#     MAX_PAGES = 7
#
#     def parse(self, response: scrapy.http.Response):
#         # Преобразуем JSON-ответ в словарь Python
#         data = json.loads(response.text)
#
#         # Извлекаем категорию из URL
#         try:
#             if 'root_category_slug=' not in response.url:
#                 raise ValueError("Параметр 'root_category_slug' отсутствует в URL")
#
#             category_slug = response.url.split('root_category_slug=')[1].split('&')[0]
#         except (IndexError, ValueError) as e:
#             self.logger.error(f"Ошибка при извлечении категории из URL: {response.url}. Ошибка: {e}")
#             return
#
#         category_name = self.get_category_name(category_slug)
#
#         # Добавляем категорию как отдельную строку
#         yield {
#             'category': category_name,
#             'type': 'category_header'  # Метка для обозначения строки с категорией
#         }
#
#         # Извлекаем список товаров
#         products = data.get('results', [])
#         for product in products:
#             # Извлекаем основные данные о товаре
#             item = {
#                 'timestamp': datetime.now().isoformat(),
#                 'RPC': product.get('uuid'),
#                 'url': product.get('product_url'),
#                 'title': product.get('name'),
#                 'marketing_tags': [label['title'] for label in product.get('filter_labels', [])],
#                 'brand': product.get('slug', '').split('-')[0].capitalize(),
#                 'section': [
#                     product.get('category', {}).get('parent', {}).get('name'),
#                     product.get('category', {}).get('name')
#                 ],
#                 'price_data': {
#                     "current": round(float(product.get('price', 0)), 2),
#                     "original": round(float(product.get('prev_price', 0)), 2) if product.get('prev_price') else None,
#                     "sale_tag": f"Скидка {round(((float(product.get('prev_price', 0)) - float(product.get('price', 0))) / float(product.get('prev_price', 0))) * 100, 2)} %" if product.get('prev_price') else "Скидка 0 %",
#                 },
#                 'stock': {
#                     "in_stock": product.get('quantity', 0) > 0,
#                     "count": product.get('quantity', 0),
#                 },
#                 'assets': {
#                     "main_image": product.get('image_url'),  # Ссылка на основное изображение товара.
#                     "set_images": [product.get('image_url')] if product.get('image_url') else [],  # Список ссылок на все изображения товара.
#                     "view360": [],
#                     "video": [],
#                 },
#                 'metadata': {
#                     "uuid": product.get('uuid'),
#                     "vendor_code": product.get('vendor_code'),
#                     "name": product.get('name'),
#                     "subname": product.get('subname'),
#                     "status": product.get('status'),
#                     "quantity_total": product.get('quantity_total'),
#                     "color": product.get('action_labels', [{}])[0].get('color'),
#                 },
#                 'variants': len(product.get('filter_labels', [{}])[0].get('values', [])),
#                 'category': category_name,  # Добавляем категорию в каждый товар
#             }
#
#             yield item
#
#         # Проверяем, есть ли следующая страница
#         meta = data.get('meta', {})
#         current_page = meta.get('current_page', 1)
#         self.logger.info(f"Current_page: {current_page}, Max_pages: {self.MAX_PAGES}")
#
#         if current_page < self.MAX_PAGES:
#             next_page = current_page + 1
#             next_url = response.url.split('&page=')[0] + f'&page={next_page}&per_page=20&root_category_slug={category_slug}'
#             self.logger.info(f"Requesting next page: {next_url}")
#             yield scrapy.Request(next_url, callback=self.parse)
#
#     def get_category_name(self, category_slug):
#         """Преобразует slug категории в читаемое название."""
#         category_mapping = {
#             'vino': 'Вино',
#             'krepkiy-alkogol': 'Крепкий алкоголь',
#             'slaboalkogolnye-napitki-2': 'Слабоалкогольные напитки',
#         }
#         return category_mapping.get(category_slug, category_slug.capitalize())
#
