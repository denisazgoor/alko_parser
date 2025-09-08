import scrapy
import json
from datetime import datetime


class AlkotekaSpider(scrapy.Spider):
    name = 'alkoteka'
    allowed_domains = ['alkoteka.com']
    start_urls = [
        # 'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page=1&per_page=20&root_category_slug=vino',
        'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page=1&per_page=20&root_category_slug=krepkiy-alkogol',
        # 'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page=1&per_page=20&root_category_slug=slaboalkogolnye-napitki-2',
    ]

    def parse(self, response):
        # Преобразуем JSON-ответ в словарь Python
        data = json.loads(response.text)

        # Извлекаем список товаров
        products = data.get('results', [])
        # discount_percentage =

        for product in products:
            # Извлекаем основные данные о товаре
            item = {
                'timestamp': datetime.now(),
                'RPC': product.get('uuid'),
                'url': product.get('product_url'),
                'title': product.get('name'),
                'marketing_tags': [],
                'brand': product.get('slug').split('-')[0].capitalize(),
                'section': [],
                'price_data': {
                                "current": round(float(product.get('price')), 2),  # Цена со скидкой, если скидки нет то = original.
                                "original": None if product.get('prev_price') is None else round(float(product.get('prev_price')), 2),  # Оригинальная цена.
                                "sale_tag": f"Скидка {round(float((product.get('prev_price') / float(product.get('price')) - 1) * 100), 2) if product.get('prev_price') is not None else 0} %",  # Если есть скидка на товар то необходимо вычислить процент скидки и записать формате: "Скидка {discount_percentage}%".
                            },
                'stock': {
                            "in_stock": False if product.get('quantity') == 0 else True,  # Есть товар в наличии в магазине или нет.
                            "count": product.get('quantity'),  # Если есть возможность получить информацию о количестве оставшегося товара в наличии, иначе 0.
                        },
                'assets': {
                            "main_image": product.get('image_url'),  # Ссылка на основное изображение товара.
                            "set_images": [product.get('image_url'), ],  # Список ссылок на все изображения товара.
                            "view360": [product.get('image_url'), ],  # Список ссылок на изображения в формате 360.
                            "video": ["str"]  # Список ссылок на видео/видеообложки товара.
                        },
                # 'metadata': {
                #             "__description": "str",  # Описание товара
                #             "KEY": "str",
                #             "KEY": "str",
                #             "KEY": "str"
                #             # Также в metadata необходимо добавить все характеристики товара которые могут быть на странице.
                #             # Например: Артикул, Код товара, Цвет, Объем, Страна производитель и т.д.
                #             # Где KEY - наименование характеристики.
                #         },
                'variants': 1 if len(product.get('filter_labels')[0]['values']) == 2 else len(product.get('filter_labels')[0]['values']),      # Кол-во вариантов у товара в карточке (За вариант считать только цвет или объем/масса. Размер у одежды или обуви варинтами не считаются).

                # 'uuid': product.get('uuid'),
                # 'name': product.get('name'),
                # 'slug': product.get('slug'),
                # 'category_slug': product.get('category_slug'),
                # 'price': product.get('price'),
                # 'vendor_code': product.get('vendor_code'),
                # 'subname': product.get('subname'),
                # 'new': product.get('new'),
                # 'recomended': product.get('recomended'),
                # 'available': product.get('available'),
            }

            # Извлекаем фильтры (характеристики)
            filters = product.get('filters', [])
            for filter_item in filters:
                code = filter_item.get('code')
                value = filter_item.get('value')
                if code and value:
                    item[code] = value

            yield item

        # # Проверяем, есть ли следующая страница
        # meta = data.get('meta', {})
        # current_page = meta.get('current_page', 1)
        # # total = meta.get('total', 1)
        # total = 6
        #
        # if current_page < total:
        #     next_page = current_page + 1
        #     next_url = f'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page={next_page}&per_page=20&root_category_slug=vino'
        #     yield scrapy.Request(next_url, callback=self.parse)
