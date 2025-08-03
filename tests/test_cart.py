import requests

from allure_commons._allure import step
from allure_commons.types import AttachmentType
from selene import browser, have

import allure

LOGIN = "example1235@example.com"
PASSWORD = "123456"
WEB_URL = "https://demowebshop.tricentis.com/"
API_URL = "https://demowebshop.tricentis.com/"


def test_add_product_with_auth_user():
    with step("Авторизация через API"):
        result = requests.post(
        url=API_URL + "/login",
        data={
            "Email": LOGIN,
            "Password": PASSWORD,
            "RememberMe": False
            },
        allow_redirects=False
    )
        allure.attach(body=result.text, name="Response", attachment_type=AttachmentType.TEXT, extension="txt")
        allure.attach(body=str(result.cookies), name="Cookies", attachment_type=AttachmentType.TEXT, extension="txt")

    with step("Получение cookie"):
         cookie = result.cookies.get("NOPCOMMERCE.AUTH")
         browser.open(WEB_URL)
         browser.driver.add_cookie({"name": "NOPCOMMERCE.AUTH", "value": cookie})
         browser.open(WEB_URL)

    with step('Проверка успешной авторизации'):
         browser.element(".account").should(have.text(LOGIN))

    with step('Добавить товар в корзину через API'):
        response = requests.post(url=WEB_URL + 'addproducttocart/catalog/43/1/1',
                                  cookies={'NOPCOMMERCE.AUTH': cookie})


    with step("Переход в корзину через UI"):
        browser.open('https://demowebshop.tricentis.com/')
        browser.driver.add_cookie({"name": "NOPCOMMERCE.AUTH", "value": cookie})
        browser.open('https://demowebshop.tricentis.com/cart')

    with step("Проверка добавления товара в корзину через UI"):
        browser.element('.product-name').should(have.exact_text('Smartphone'))

    with step('Очистка корзины'):
        browser.element('.qty-input').set_value('0').press_enter()


def test_add_product_without_auth():
    with step('Добавить товар в корзину через API'):
        response = requests.post(url=WEB_URL + 'addproducttocart/catalog/43/1/1')
        cookie = response.cookies.get("Nop.customer")
        allure.attach(str(response.text), 'Response text', attachment_type=AttachmentType.TEXT)

    with step("Проверка статус-кода после добавления товара"):
        assert response.status_code == 200
        allure.attach(f'Response status code: {response.status_code}', 'Status Code',
                  attachment_type=AttachmentType.TEXT)

    with step("Проверка добавления товара в корзину через UI"):
        browser.open('https://demowebshop.tricentis.com/')
        browser.driver.add_cookie({"name": "Nop.customer", "value": cookie})
        browser.open('https://demowebshop.tricentis.com/cart')
        browser.element('.product-name').should(have.exact_text('Smartphone'))

    with step('Очистка корзины'):
        browser.element('.qty-input').set_value('0').press_enter()