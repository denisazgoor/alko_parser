import scrapy
import json


class AlkotekaSpider(scrapy.Spider):
    name = 'alkoteka'
    allowed_domains = ['alkoteka.com']
    start_urls = [
        'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page=1&per_page=20&root_category_slug=vino',
        # 'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page=1&per_page=20&root_category_slug=krepkiy-alkogol',
        # 'https://alkoteka.com/web-api/v1/product?city_uuid=4a70f9e0-46ae-11e7-83ff-00155d026416&page=1&per_page=20&root_category_slug=slaboalkogolnye-napitki-2',
    ]

    def parse(self, response):
        # Преобразуем JSON-ответ в словарь Python
        data = json.loads(response.text)

        # Извлекаем список товаров
        products = data.get('results', [])
        for product in products:
            # Извлекаем основные данные о товаре
            item = {
                'uuid': product.get('uuid'),
                'name': product.get('name'),
                'slug': product.get('slug'),
                'category_slug': product.get('category_slug'),
                'price': product.get('price'),
                'vendor_code': product.get('vendor_code'),
                'subname': product.get('subname'),
                'new': product.get('new'),
                'recomended': product.get('recomended'),
                'available': product.get('available'),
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
